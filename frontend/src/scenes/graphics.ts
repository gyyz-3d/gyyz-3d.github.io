import {
  AmbientLight,
  Box3,
  AnimationMixer,
  DirectionalLight,
  Group,
  Object3D,
  PCFShadowMap,
  PerspectiveCamera,
  OrthographicCamera,
  Scene,
  Spherical,
  Vector3,
  WebGPURenderer,
} from "three/webgpu";
import { fly, framing } from "./campus-flight";
import { bearing, edgePosition, neighbors, sightline, type PinBox } from "./campus-navigation";
import { loadModel, releaseModel, type ViewerProgress } from "./graphics-load";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

export type { ViewerProgress };
const zones = ["plaza", "courts", "hill", "sport"] as const;
export type CampusPose = {
  target: readonly [number, number, number];
  offset: readonly [number, number, number];
  span: number;
  minHeight?: number;
  shortHeight?: number;
  /** Half-width around the orbit target to keep clear of captions, in model units. */
  captionClearance?: number;
  /** Corners of a detail that should remain clear of arrows and captions. */
  pinClearance?: readonly (readonly [number, number, number])[];
  dorms?: [number, number, number, number][];
  perspective?: boolean;
  yawLimit?: number;
  /** Cap the vertical field of view for tall subjects on portrait screens. */
  maxFov?: number;
};
export type CampusView = CampusPose & {
  area: string;
  id: string;
  zone: (typeof zones)[number];
  url: string;
};
type Report = (progress: ViewerProgress) => void;

type CampusPin = {
  anchor: CampusView["target"];
  area?: string;
  residence?: string;
  element: HTMLElement;
};

// Project in CSS pixels, independent of drawing-buffer resolution. Reserve a
// complete touch target for each dot. On an edge-on view the menu stays
// available even when two areas project to the same point.
function placePins(
  pins: CampusPin[],
  camera: OrthographicCamera | PerspectiveCamera,
  canvas: HTMLCanvasElement,
  aim: Vector3,
  solids: Object3D[],
  area?: string,
  stop?: string,
  view?: CampusPose,
) {
  const width = canvas.clientWidth,
    height = canvas.clientHeight;
  const point = new Vector3();
  const projectVisible = sightline(camera, solids);
  const nearby = stop ? neighbors.get(stop) : undefined;
  const arrows: { element: HTMLElement; angle: number }[] = [];
  const shown: { x: number; y: number; element: HTMLElement }[] = [];
  const occupied: PinBox[] = [];
  if (area) {
    for (const control of canvas.parentElement?.querySelectorAll<HTMLElement>(
      "[data-back], [data-closeup], [data-yard], [data-gate]",
    ) ?? []) {
      const w = control.offsetWidth / 2,
        h = control.offsetHeight / 2;
      occupied.push({
        x: control.offsetLeft - canvas.offsetLeft + w,
        y: control.offsetTop - canvas.offsetTop + h,
        w,
        h,
      });
    }
  }
  const hide = (element: HTMLElement) => {
    // Keep arrow keys and Home working when zoom moves a focused pin offscreen.
    if (document.activeElement === element) canvas.parentElement?.focus({ preventScroll: true });
    element.hidden = true;
  };
  for (const { anchor, element, area: region, residence } of pins) {
    if (residence) {
      // Show each roof number only at its own residence stop.
      if (residence !== stop) {
        element.hidden = true;
        continue;
      }
      point.set(...anchor).project(camera);
      const x = ((1 + point.x) * width) / 2,
        y = ((1 - point.y) * height) / 2;
      const w = height < 170 ? 10 : 13,
        h = height < 170 ? 7 : 10;
      element.hidden =
        Math.abs(point.z) > 1 ||
        x < w ||
        x > width - w ||
        y < h ||
        y > height - h ||
        occupied.some((box) => Math.abs(box.x - x) < box.w + w && Math.abs(box.y - y) < box.h + h);
      if (!element.hidden) {
        element.style.left = x + "px";
        element.style.top = y + "px";
        occupied.push({ x, y, w, h });
      }
      continue;
    }
    const id = element.dataset.landmark;
    const linked = id && nearby?.has(id);
    if (
      (!linked && region !== area) ||
      (stop && (id === stop || (!linked && camera instanceof PerspectiveCamera)))
    ) {
      hide(element);
      continue;
    }
    const offscreen = () => {
      if (linked || !stop) arrows.push({ element, angle: bearing(camera, aim, anchor) });
      else hide(element);
    };
    // At the fountain aim for the passage, below the flag on the plaza axis.
    const visible = projectVisible(
      stop === "entrance" && id === "admin" ? [291, 6, 468] : anchor,
      id,
    );
    if (!visible) {
      offscreen();
      continue;
    }
    let x = ((1 + visible.x) * width) / 2;
    let y = ((1 - visible.y) * height) / 2;
    element.removeAttribute("data-arrow");
    // The gate, Yiqun and academy line up vertically. Keep all three
    // individually tappable when large text leaves very little map height.
    const size =
      area === "study" && !stop ? Math.min(44, Math.max(24, Math.floor(height * 0.21))) : 44;
    element.style.setProperty("--pin-size", size + "px");
    const back = occupied[0];
    if (area && back) {
      // Move dots just clear of Back, keeping them on the building when possible.
      const right = back.x + back.w + 24 - x,
        down = back.y + back.h + 24 - y;
      if (right > 0 && down > 0 && (!stop || Math.min(right, down) <= 14)) {
        if (right < down) x += right;
        else y += down;
      }
    }
    x = Math.max(size / 2, Math.min(width - size / 2, x));
    y = Math.max(size / 2, Math.min(height - size / 2, y));
    if (
      stop &&
      occupied.some((box) => Math.abs(box.x - x) < box.w + 24 && Math.abs(box.y - y) < box.h + 24)
    ) {
      offscreen();
      continue;
    }
    for (const other of shown) {
      const dx = x - other.x,
        dy = y - other.y;
      if (Math.max(Math.abs(dx), Math.abs(dy)) >= size) continue;
      // Allow a few pixels for compressed landscape layouts, never shift a
      // building pin all the way onto the next roof.
      if (region && (stop || Math.max(Math.abs(dx), Math.abs(dy)) < size - 6)) break;
      if (Math.abs(dx) > Math.abs(dy)) x = other.x + Math.sign(dx) * size;
      else y = other.y + Math.sign(dy) * size;
    }
    if (
      x < size / 2 ||
      y < size / 2 ||
      x > width - size / 2 ||
      y > height - size / 2 ||
      shown.some((other) => Math.max(Math.abs(x - other.x), Math.abs(y - other.y)) < size - 0.01)
    ) {
      offscreen();
      continue;
    }
    element.style.left = (x / width) * 100 + "%";
    element.style.top = (y / height) * 100 + "%";
    element.hidden = false;
    shown.push({ x, y, element });
  }
  // Place arrows only after the actual roof targets have reserved their space.
  const dots = shown.map(({ x, y }) => ({ x, y, w: 22, h: 22 }));
  occupied.push(...dots);
  // Follow the protected part of the facade through rotation, zoom and viewport changes.
  const clear = view?.pinClearance;
  let subject: PinBox | undefined;
  if (clear) {
    let left = width,
      right = 0,
      top = height,
      bottom = 0;
    for (const corner of clear) {
      point.set(...corner).project(camera);
      if (Math.abs(point.z) > 1) continue;
      const x = ((1 + point.x) * width) / 2,
        y = ((1 - point.y) * height) / 2;
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
    if (left < right && top < bottom) {
      subject = {
        x: (left + right) / 2,
        y: (top + bottom) / 2,
        w: (right - left) / 2 + 3,
        h: (bottom - top) / 2 + 3,
      };
      occupied.push(subject);
    }
  }
  for (const { element, angle } of arrows) {
    // Even at maximum zoom navigation takes priority over the subject.
    const box =
      edgePosition(angle, width, height, occupied) ??
      (subject &&
        edgePosition(
          angle,
          width,
          height,
          occupied.filter((b) => b !== subject),
        ));
    if (!box) {
      hide(element);
      continue;
    }
    occupied.push(box);
    const { x, y } = box;
    element.style.left = x + "px";
    element.style.top = y + "px";
    element.style.setProperty("--pin-size", "44px");
    element.style.setProperty("--bearing", angle + "rad");
    element.setAttribute("data-arrow", "");
    element.hidden = false;
    shown.push({ x, y, element });
  }
  // Captions can use the transparent padding around a yellow dot.
  for (const box of dots) {
    box.w = box.h = 17;
  }
  // Reserve the subject only after placing every navigation button. Zooming
  // may collapse a label on a narrow screen, but its arrow stays available.
  const captionClearance = view?.captionClearance;
  if (captionClearance && camera instanceof OrthographicCamera) {
    const r = (captionClearance * width * camera.zoom) / (camera.right - camera.left);
    occupied.push({ x: width / 2, y: height / 2, w: r, h: r });
  }
  for (const { x, y, element } of shown) {
    const caption = element.dataset.caption ?? "";
    const grade = element.hasAttribute("data-grade");
    const font = width < 350 ? 12 : 14;
    const w = Math.min(
      92,
      width * 0.23,
      8 + font * [...caption].reduce((sum, c) => sum + (/[一-龥]/.test(c) ? 0.5 : 0.3), 0),
    );
    const arrow = element.hasAttribute("data-arrow");
    const gap = arrow ? 40 : 34;
    const rows = (arrow ? y < height / 2 : grade) ? [y + gap, y - gap] : [y - gap, y + gap];
    const clamp = (x: number) => Math.max(w + 4, Math.min(width - w - 4, x));
    const candidates = [0, 14, 32].flatMap((extra) =>
      [0, -12, 12, -22, 22].flatMap((shift) =>
        rows.map((cy) => ({
          x: clamp(x + shift),
          y: cy + Math.sign(cy - y) * extra,
          w,
          h: 15,
          extra,
        })),
      ),
    );
    // When two routes share a bearing, the inner side may be the only free
    // space for a name. Leave the entire button clear and the text upright.
    for (const sign of [-1, 1]) {
      const side = x + sign * (w + (arrow ? 28 : 20));
      if (side >= w + 4 && side <= width - w - 4)
        candidates.push({ x: side, y, w, h: 15, extra: 0 });
    }
    const label = candidates.find(
      (candidate) =>
        candidate.y >= 16 &&
        candidate.y <= height - 16 &&
        !occupied.some(
          (box) =>
            Math.abs(box.x - candidate.x) < box.w + w + 3 &&
            Math.abs(box.y - candidate.y) < box.h + candidate.h,
        ),
    );
    if (label) occupied.push(label);
    element.style.setProperty("--pin-shift", (label?.x ?? clamp(x)) - x + "px");
    element.style.setProperty("--pin-gap", gap - 34 + (label?.extra ?? 0) + "px");
    element.toggleAttribute("data-below", label ? label.y > y : y < height / 2);
    element.toggleAttribute("data-side", label?.y === y);
    element.toggleAttribute("data-compact", !label || (!!subject && height < 170));
  }
}

export class GraphicsUnavailable extends Error {}

export type CampusViewer = {
  survey(area: string, pose: CampusPose): void;
  focus(view: CampusView, onProgress: Report): Promise<void>;
  /** Reframe the current stop without changing geometry or starting a download. */
  reframe(pose: CampusPose): void;
  /** Orbit around the model by `degrees` (positive = camera moves clockwise seen from above). */
  rotate(degrees: number): void;
  /** Multiply the view magnification by `factor` (clamped). */
  zoom(factor: number): void;
  /** Restore the authored camera pose. */
  reset(): void;
  dispose(): Promise<void>;
};

const ZOOM_MIN = 0.7;
const ZOOM_MAX = 5;
const KEY_YAW = 15;
const KEY_PITCH = 6;

/**
 * Open the interactive campus viewer inside `container` (the focusable stage).
 * Renders only on demand: after control changes, resizes and when the tab becomes visible.
 */
export async function openCampusViewer(
  container: HTMLElement,
  modelUrl: string,
  signal: AbortSignal,
  onLoss: () => void,
  onProgress: Report,
  onReset: () => void,
  pins: CampusPin[] = [],
): Promise<CampusViewer> {
  signal.throwIfAborted();
  const renderer = new WebGPURenderer({ alpha: true, antialias: true });
  const canvas = renderer.domElement as HTMLCanvasElement;
  const scene = new Scene();
  let model: Group | undefined;
  let controls: OrbitControls | undefined;
  let observer: ResizeObserver | undefined;
  let frame = 0;
  let disposed = false;
  const key = new DirectionalLight(0xffecd1, 2.2);
  const overview = new OrthographicCamera();
  const closeup = new PerspectiveCamera(45, 1, 0.1, 3000);
  let camera: OrthographicCamera | PerspectiveCamera = overview;
  let view: CampusPose | undefined;
  let area: string | undefined;
  let stop: string | undefined;
  let flight: ReturnType<typeof fly> | undefined;
  let origin: ReturnType<typeof framing> | undefined;
  let displayed: OrthographicCamera | PerspectiveCamera = overview;
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const finish = () => {
    origin = flight = undefined;
    container.removeAttribute("data-moving");
  };
  let hero: OrthographicCamera;
  let position: Vector3;
  let target: Vector3;
  let detail: { base: Object3D; model: Group } | undefined;
  let pending:
    { zone: string; abort: AbortController; report: Report; ready: Promise<void> } | undefined;
  renderer.setClearColor(0, 0);
  canvas.setAttribute("aria-hidden", "true");

  const lost = () => {
    if (!disposed && !signal.aborted) onLoss();
  };
  const updatePins = () => {
    if (!pins.length || !model || !controls) return;
    placePins(
      pins,
      camera,
      canvas,
      controls.target,
      detail ? [model, detail.model] : [model],
      area,
      stop,
      view,
    );
  };
  const draw = (now: number) => {
    frame = 0;
    if (disposed || document.hidden) return;
    if (origin) {
      project();
      flight = fly(origin, framing(camera, controls!.target));
      origin = undefined;
    }
    const next = motion.matches
      ? undefined
      : flight?.sample(now, canvas.clientWidth / Math.max(1, canvas.clientHeight));
    displayed = next ?? camera;
    renderer.render(scene, displayed);
    if (next) schedule();
    else {
      finish();
      updatePins();
    }
  };
  const schedule = () => {
    if (frame || disposed || document.hidden) return;
    frame = requestAnimationFrame(draw);
  };
  const onVisibility = () => schedule();
  const sphericalOffset = () => {
    const target = controls!.target;
    return new Spherical().setFromVector3(camera.position.clone().sub(target));
  };
  const orbit = (yawDegrees: number, pitchDegrees: number) => {
    if (!controls) return;
    finish();
    const spherical = sphericalOffset();
    spherical.theta += (yawDegrees * Math.PI) / 180;
    spherical.phi = Math.max(
      controls.minPolarAngle,
      Math.min(controls.maxPolarAngle, spherical.phi + (pitchDegrees * Math.PI) / 180),
    );
    camera.position.setFromSpherical(spherical).add(controls.target);
    camera.lookAt(controls.target);
    controls.update();
    schedule();
  };
  const zoom = (factor: number) => {
    if (!controls) return;
    finish();
    if (!Number.isFinite(factor) || factor <= 0) return;
    if (camera instanceof PerspectiveCamera) {
      const offset = camera.position.clone().sub(controls.target);
      offset.setLength(
        Math.max(controls.minDistance, Math.min(controls.maxDistance, offset.length() / factor)),
      );
      camera.position.copy(controls.target).add(offset);
    } else {
      camera.zoom = Math.max(controls.minZoom, Math.min(controls.maxZoom, camera.zoom * factor));
    }
    camera.updateProjectionMatrix();
    controls.update();
    schedule();
  };
  const reset = () => {
    if (disposed) return;
    clearZone();
    area = stop = undefined;
    setCamera();
    onReset();
  };
  const onKey = (event: KeyboardEvent) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    switch (event.key) {
      case "ArrowLeft":
        orbit(-KEY_YAW, 0);
        break;
      case "ArrowRight":
        orbit(KEY_YAW, 0);
        break;
      case "ArrowUp":
        orbit(0, -KEY_PITCH);
        break;
      case "ArrowDown":
        orbit(0, KEY_PITCH);
        break;
      case "+":
      case "=":
        zoom(1.25);
        break;
      case "-":
      case "_":
        zoom(0.8);
        break;
      case "0":
      case "Home":
        reset();
        break;
      default:
        return;
    }
    event.preventDefault();
  };
  const project = () => {
    const aspect = Math.max(1, canvas.clientWidth) / Math.max(1, canvas.clientHeight);
    const span = view?.span ?? (hero.right - hero.left) * 1.06;
    // A short landscape phone needs less sky to separate 44px building pins.
    const minHeight =
      view?.minHeight && !view.dorms && canvas.clientHeight < 210
        ? (view.shortHeight ?? Math.min(view.minHeight, span / 2.45))
        : view
          ? (view.minHeight ?? span / 1.75)
          : (hero.top - hero.bottom) * 1.06;
    const halfHeight = Math.max(minHeight, span / aspect) / 2;
    if (camera instanceof PerspectiveCamera && view) {
      // Keep the selected facade in frame without a fisheye view on tall phones.
      camera.aspect = aspect;
      camera.fov = Math.min(
        view.maxFov ?? 86,
        (Math.atan(halfHeight / Math.hypot(...view.offset)) * 360) / Math.PI,
      );
    } else {
      overview.top = halfHeight;
      overview.bottom = -halfHeight;
      overview.right = halfHeight * aspect;
      overview.left = -halfHeight * aspect;
    }
    camera.updateProjectionMatrix();
  };
  const resize = () => {
    const width = Math.max(1, canvas.clientWidth);
    const height = Math.max(1, canvas.clientHeight);
    project();
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2, Math.sqrt(2_500_000 / (width * height))));
    // CSS sizes the canvas; the stage reserves room for the overlaid controls.
    renderer.setSize(width, height, false);
  };

  const setCamera = (next?: CampusPose) => {
    if (controls && !motion.matches) {
      origin = origin ?? flight?.current ?? framing(camera, controls.target);
      flight = undefined;
      container.setAttribute("data-moving", "");
    } else finish();
    controls?.dispose();
    view = next;
    camera = next?.perspective ? closeup : overview;
    const aim = next ? new Vector3(...next.target) : target;
    camera.position.copy(next ? new Vector3(...next.offset).add(aim) : position);
    camera.zoom = next ? 1 : hero.zoom;
    const offset = camera.position.clone().sub(aim);
    const { phi, theta, radius } = new Spherical().setFromVector3(offset);
    controls = new OrbitControls(camera, canvas);
    controls.target.copy(aim);
    controls.enablePan = false;
    controls.enableDamping = false;
    controls.minZoom = camera.zoom * ZOOM_MIN;
    controls.maxZoom = camera.zoom * ZOOM_MAX;
    if (next?.perspective) {
      // Keep ground-level views inside the clear sightline between courtyard wings
      // or gate piers. OrbitControls applies these limits to every input method.
      const degree = Math.PI / 180;
      const yaw = (next.yawLimit ?? 22) * degree;
      controls.minAzimuthAngle = theta - yaw;
      controls.maxAzimuthAngle = theta + yaw;
      controls.minPolarAngle = phi - 40 * degree;
      controls.maxPolarAngle = phi + 2 * degree;
      controls.minDistance = radius * 0.5;
      controls.maxDistance = radius * 1.1;
    } else {
      controls.minPolarAngle = Math.min(0.3, phi);
      controls.maxPolarAngle = Math.max(phi, 1.35);
    }
    controls.update();
    controls.addEventListener("start", () => {
      if (!flight && !origin) return;
      finish();
      schedule();
    });
    controls.addEventListener("change", schedule);
    project();
    schedule();
  };

  const clearZone = () => {
    pending?.abort.abort();
    pending = undefined;
    if (detail) {
      detail.base.visible = true;
      releaseModel(detail.model);
      detail = undefined;
      key.shadow.needsUpdate = true;
    }
  };

  const focus = async (next: CampusView, report: Report) => {
    signal.throwIfAborted();
    if (disposed) throw new DOMException("Viewer closed", "AbortError");
    const base = model?.getObjectByName("zone_" + next.zone);
    if (!base) throw new Error("Missing campus zone");
    area = next.area;
    stop = next.id;
    if (pending?.zone === next.zone) {
      setCamera(next);
      pending.report = report;
      return pending.ready;
    }
    if (detail && detail.base === base) {
      setCamera(next);
      return;
    }
    clearZone();
    setCamera(next);
    const abort = new AbortController();
    const load = async () => {
      const decoded = await loadModel(next.url, abort.signal, (p) => pending?.report(p));
      if (abort.signal.aborted || !decoded.scene.getObjectByName("detail_" + next.zone)) {
        releaseModel(decoded.scene);
        abort.signal.throwIfAborted();
        throw new Error("Unexpected campus detail");
      }
      detail = { base, model: decoded.scene };
      base.visible = false;
      scene.add(decoded.scene);
      key.shadow.needsUpdate = true;
      try {
        renderer.render(scene, displayed);
        schedule();
      } catch (error) {
        clearZone();
        schedule();
        throw error;
      }
    };
    pending = { zone: next.zone, abort, report, ready: Promise.resolve() };
    try {
      pending.ready = load();
      await pending.ready;
    } finally {
      if (pending?.abort === abort) pending = undefined;
    }
  };

  const onAbort = () => void dispose();
  const dispose = async () => {
    if (disposed) return;
    disposed = true;
    finish();
    cancelAnimationFrame(frame);
    observer?.disconnect();
    document.removeEventListener("visibilitychange", onVisibility);
    container.removeEventListener("keydown", onKey);
    canvas.removeEventListener("webglcontextlost", lost);
    controls?.dispose();
    canvas.remove();
    signal.removeEventListener("abort", onAbort);
    clearZone();
    if (model) releaseModel(model);
    key.dispose();
    scene.clear();
    try {
      await renderer.dispose();
    } catch {
      // A renderer whose backend never initialized has nothing to release.
    }
  };

  try {
    // WebGPURenderer falls back to its WebGL2 backend when WebGPU is absent.
    try {
      await renderer.init();
    } catch {
      throw new GraphicsUnavailable();
    }
    renderer.onDeviceLost = lost;
    canvas.addEventListener("webglcontextlost", lost);
    signal.throwIfAborted();
    const decoded = await loadModel(modelUrl, signal, onProgress);
    model = decoded.scene;
    signal.throwIfAborted();
    // Earlier single-file exports share the hero camera name but use an
    // incompatible world scale. Never frame those with the new close-ups.
    if (zones.some((zone) => !decoded.scene.getObjectByName("zone_" + zone))) {
      throw new Error("Incompatible campus overview");
    }
    const authored = decoded.cameras.find((item) => item.name === "Hero_Camera");
    if (!(authored instanceof OrthographicCamera)) throw new Error("Missing authored camera");
    hero = authored;
    // The clip starts and ends on the poster pose; sample it for the Reset pose.
    const clip = decoded.animations.find((item) => item.name === "Hero_Orbit_4s");
    if (clip) new AnimationMixer(model).clipAction(clip).play().getMixer().setTime(0);
    model.updateMatrixWorld(true);
    position = hero.getWorldPosition(new Vector3());
    const forward = hero.getWorldDirection(new Vector3());
    // Orbit around the point on the view ray nearest the model's centre.
    const center = new Box3().setFromObject(model).getCenter(new Vector3());
    target = position.clone().addScaledVector(forward, center.sub(position).dot(forward));
    overview.near = hero.near;
    overview.far = hero.far;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    key.target.position.set(350, 0, 320);
    key.position.set(-170, 960, 920);
    key.castShadow = true;
    const compact = container.clientWidth <= 640;
    const size = compact ? 1024 : 2048;
    key.shadow.mapSize.set(size, size);
    key.shadow.intensity = 0.68;
    // Each texel spans twice as much ground on the smaller shadow map.
    // Keep the blur footprint stable and avoid striping on the dining plaza.
    key.shadow.bias = compact ? -0.0003 : -0.00016;
    key.shadow.normalBias = 0.34;
    key.shadow.radius = compact ? 0.75 : 1.5;
    key.shadow.autoUpdate = false;
    key.shadow.needsUpdate = true;
    Object.assign(key.shadow.camera, {
      near: 150,
      far: 2450,
      left: -490,
      right: 490,
      top: 490,
      bottom: -490,
    });
    key.shadow.camera.updateProjectionMatrix();
    scene.add(model, new AmbientLight(0xe5edff, 1.65), key, key.target);
    container.append(canvas);
    setCamera();
    resize();
    renderer.render(scene, camera);
    updatePins();
    signal.throwIfAborted();
    canvas.dataset.backend =
      "isWebGPUBackend" in renderer.backend && renderer.backend.isWebGPUBackend
        ? "webgpu"
        : "webgl";
    container.addEventListener("keydown", onKey);
    observer = new ResizeObserver(() => {
      resize();
      schedule();
    });
    observer.observe(container);
    document.addEventListener("visibilitychange", onVisibility);
    signal.addEventListener("abort", onAbort, { once: true });
    return {
      focus,
      survey(region, pose) {
        if (region !== area || pending) clearZone();
        area = region;
        stop = undefined;
        setCamera(pose);
      },
      reframe: setCamera,
      rotate: (degrees) => orbit(degrees, 0),
      zoom,
      reset,
      dispose,
    };
  } catch (error) {
    await dispose();
    throw error;
  }
}
