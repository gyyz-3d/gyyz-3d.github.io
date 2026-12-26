import {
  AnimationMixer,
  Box3,
  DirectionalLight,
  Fog,
  Group,
  HemisphereLight,
  Object3D,
  OrthographicCamera,
  PCFShadowMap,
  PerspectiveCamera,
  Scene,
  Spherical,
  Vector3,
  WebGPURenderer,
} from "three/webgpu";
import {
  bindPlazaLanding,
  pickPlaza,
  plazaWalk,
  type WalkEvents,
} from "./plaza-walk";
import { type GroundPoint, onPlaza, plazaFloor } from "./plaza-ground";
import { type WalkQuality, walkQuality } from "./walk-quality";
import { fly, framing } from "./campus-flight";
import {
  bearing,
  edgePosition,
  type PinBox,
  showPin,
  sightline,
  zoomDestination,
} from "./campus-navigation";
import { loadModel, releaseModel, type ViewerProgress } from "./graphics-load";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

export type { ViewerProgress };
const zoneSets = {
  guiyang: [
    "plaza",
    "courts",
    "intl",
    "history",
    "hill",
    "garden",
    "bi-garden",
    "centenary",
    "spring-fruit",
    "yiqi",
    "zhuguang",
    "north",
    "residences",
    "services",
    "boya",
    "sport",
    "east-sport",
  ],
  xingtan: ["river", "class", "field", "hall"],
} as const;
export type CampusId = keyof typeof zoneSets;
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
  /** Maximum rise above the initial viewing angle, in degrees under cover. */
  pitchLimit?: number;
  /** Cap the vertical field of view for tall subjects on portrait screens. */
  maxFov?: number;
};
export type CampusView = CampusPose & {
  parent?: string;
  area: string;
  id: string;
  zone: (typeof zoneSets)[CampusId][number];
  url: string;
};
type Report = (progress: ViewerProgress) => void;

type CampusPin = {
  anchor: CampusView["target"];
  area?: string;
  id: string;
  parent?: string;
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
  stop?: CampusView,
  view?: CampusPose,
) {
  const width = canvas.clientWidth,
    height = canvas.clientHeight;
  const point = new Vector3();
  const projectVisible = sightline(camera, solids);
  const arrows: { element: HTMLElement; angle: number }[] = [];
  const shown: { x: number; y: number; element: HTMLElement }[] = [];
  const occupied: PinBox[] = [];
  let back: PinBox | undefined;
  for (
    const control of canvas.parentElement?.querySelectorAll<HTMLElement>(
      "[data-back], [data-closeup], [data-yard], [data-gate], [data-walk-start]",
    ) ?? []
  ) {
    const w = control.offsetWidth / 2,
      h = control.offsetHeight / 2;
    const box = {
      x: control.offsetLeft - canvas.offsetLeft + w,
      y: control.offsetTop - canvas.offsetTop + h,
      w,
      h,
    };
    if (control.hasAttribute("data-back")) back = box;
    occupied.push(box);
  }
  const tools = canvas.parentElement?.parentElement?.querySelector(
    ".tour-tools",
  );
  if (tools) {
    const rect = tools.getBoundingClientRect();
    const stage = canvas.getBoundingClientRect();
    occupied.push({
      x: rect.left - stage.left + rect.width / 2,
      y: rect.top - stage.top + rect.height / 2,
      w: rect.width / 2,
      h: rect.height / 2,
    });
  }
  const hide = (element: HTMLElement) => {
    // Keep arrow keys and Home working when zoom moves a focused pin offscreen.
    if (document.activeElement === element) {
      canvas.parentElement?.focus({ preventScroll: true });
    }
    element.hidden = true;
  };
  for (const pin of pins) {
    const { anchor, element, area: region } = pin;
    if (!showPin(pin, area, stop)) {
      hide(element);
      continue;
    }
    const id = region ? pin.id : undefined;
    const offscreen = () =>
      arrows.push({ element, angle: bearing(camera, aim, anchor) });
    // At the fountain aim for the passage, below the flag on the plaza axis.
    const visible = projectVisible(
      stop?.id === "entrance" && id === "admin" ? [291, 6, 468] : anchor,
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
    const size = stop?.dorms
      ? Math.min(44, Math.max(32, Math.floor(width * 0.13)))
      : area === "study" && !stop
      ? Math.min(44, Math.max(24, Math.floor(height * 0.21)))
      : 44;
    element.style.setProperty("--pin-size", size + "px");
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
      occupied.some(
        (box) =>
          Math.abs(box.x - x) < box.w + 24 && Math.abs(box.y - y) < box.h + 24,
      )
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
      if (region && (stop || Math.max(Math.abs(dx), Math.abs(dy)) < size - 6)) {
        break;
      }
      if (Math.abs(dx) > Math.abs(dy)) x = other.x + Math.sign(dx) * size;
      else y = other.y + Math.sign(dy) * size;
    }
    if (
      x < size / 2 ||
      y < size / 2 ||
      x > width - size / 2 ||
      y > height - size / 2 ||
      shown.some(
        (other) =>
          Math.max(Math.abs(x - other.x), Math.abs(y - other.y)) < size - 0.01,
      )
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
    const box = edgePosition(angle, width, height, occupied) ??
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
    const r = (captionClearance * width * camera.zoom) /
      (camera.right - camera.left);
    occupied.push({ x: width / 2, y: height / 2, w: r, h: r });
  }
  for (const { x, y, element } of shown) {
    if (
      element.hasAttribute("data-dorm") &&
      !element.hasAttribute("data-arrow")
    ) {
      element.removeAttribute("data-side");
      element.toggleAttribute("data-below", y < height / 2);
      element.style.setProperty("--pin-shift", "0px");
      element.style.setProperty("--pin-gap", "0px");
      continue;
    }
    const caption = element.dataset.caption ?? "";
    const grade = element.hasAttribute("data-grade");
    const font = width < 350 ? 12 : 14;
    const w = Math.min(
      92,
      width * 0.23,
      8 +
        font *
          [...caption].reduce(
            (sum, c) => sum + (/[一-龥]/.test(c) ? 0.5 : 0.3),
            0,
          ),
    );
    const arrow = element.hasAttribute("data-arrow");
    const gap = arrow ? 40 : 34;
    const rows = (arrow ? y < height / 2 : grade)
      ? [y + gap, y - gap]
      : [y - gap, y + gap];
    const clamp = (x: number) => Math.max(w + 4, Math.min(width - w - 4, x));
    const candidates = [0, 14, 32].flatMap((extra) =>
      [0, -12, 12, -22, 22].flatMap((shift) =>
        rows.map((cy) => ({
          x: clamp(x + shift),
          y: cy + Math.sign(cy - y) * extra,
          w,
          h: 15,
          extra,
        }))
      )
    );
    // When two routes share a bearing, the inner side may be the only free
    // space for a name. Leave the entire button clear and the text upright.
    for (const sign of [-1, 1]) {
      const side = x + sign * (w + (arrow ? 28 : 20));
      if (side >= w + 4 && side <= width - w - 4) {
        candidates.push({ x: side, y, w, h: 15, extra: 0 });
      }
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
    element.style.setProperty(
      "--pin-gap",
      gap - 34 + (label?.extra ?? 0) + "px",
    );
    element.toggleAttribute("data-below", label ? label.y > y : y < height / 2);
    element.toggleAttribute("data-side", label?.y === y);
    element.toggleAttribute(
      "data-compact",
      !label || (!!subject && height < 170),
    );
  }
}

export class GraphicsUnavailable extends Error {}

export type CampusViewer = {
  survey(area: string, pose: CampusPose): void;
  focus(
    view: CampusView,
    onProgress: Report,
    waitForDetail?: boolean,
  ): Promise<void>;
  /** Reframe the current stop without changing geometry or starting a download. */
  reframe(pose: CampusPose): void;
  /** Orbit around the model by `degrees` (positive = camera moves clockwise seen from above). */
  rotate(degrees: number): void;
  /** Multiply the view magnification by `factor` (clamped). */
  zoom(factor: number): void;
  startWalk(point: GroundPoint): boolean;
  endWalk(): void;
  toggleLock(): void;
  setQuality(quality: WalkQuality): void;
  /** Restore the authored camera pose. */
  reset(): void;
  dispose(): Promise<void>;
};

const ZOOM_MIN = 0.7;
const ZOOM_MAX = 5;
const KEY_YAW = 15;
const KEY_PITCH = 6;

// Spend the same shadow pixels on a smaller footprint at a landmark. Leave
// enough room for orbiting and keep a constant sun direction across swaps.
function frameShadows(
  key: DirectionalLight,
  overview: Pick<CampusPose, "target" | "span">,
  pose?: CampusPose,
) {
  const extent = pose
    ? Math.min(490, Math.max(105, pose.span * 1.8))
    : Math.min(490, overview.span * 0.6);
  key.target.position.set(...(pose ?? overview).target);
  key.position.set(-890, 830, 605).add(key.target.position);
  const texel = (2 * extent) / key.shadow.mapSize.x;
  key.shadow.bias = -0.00034 * texel;
  key.shadow.normalBias = 0.75 * texel;
  Object.assign(key.shadow.camera, {
    near: 150,
    far: 2450,
    left: -extent,
    right: extent,
    top: extent,
    bottom: -extent,
  });
  key.shadow.camera.updateProjectionMatrix();
}

/**
 * Open the interactive campus viewer inside `container` (the focusable stage).
 * Renders only on demand: after control changes, resizes and when the tab becomes visible.
 */
export async function openCampusViewer(
  container: HTMLElement,
  overviewSource: string | Promise<Response>,
  signal: AbortSignal,
  onLoss: () => void,
  onProgress: Report,
  onReset: () => void,
  onNavigate: (name: string) => void,
  pins: CampusPin[],
  campus: CampusId,
  events: WalkEvents,
): Promise<CampusViewer> {
  signal.throwIfAborted();
  const renderer = new WebGPURenderer({ alpha: true, antialias: true });
  const canvas = renderer.domElement as HTMLCanvasElement;
  const scene = new Scene();
  let model: Group | undefined;
  let controls: OrbitControls | undefined;
  let observer: ResizeObserver | undefined;
  let frame = 0;
  let pinFrame = 0;
  let disposed = false;
  const key = new DirectionalLight(0xffebc9, 3.15);
  const haze = new Fog(0xc5e4ef);
  scene.fog = haze;
  const overview = new OrthographicCamera();
  const closeup = new PerspectiveCamera(45, 1, 0.1, 3000);
  let camera: OrthographicCamera | PerspectiveCamera = overview;
  let view: CampusPose | undefined;
  let area: string | undefined;
  let stop: CampusView | undefined;
  let walk: ReturnType<typeof plazaWalk> | undefined;
  let lastWalkFrame: number | undefined;
  let hiddenAt: number | undefined;
  const quality = walkQuality(
    window.matchMedia("(pointer: coarse)").matches,
    () => events.hint("slow"),
  );
  const pauseWalk = () => {
    lastWalkFrame = undefined;
    quality.pause();
  };
  const clearWalk = () => {
    if (!walk) return;
    walk.dispose();
    walk = undefined;
    pauseWalk();
  };
  let flight: ReturnType<typeof fly> | undefined;
  let origin: ReturnType<typeof framing> | undefined;
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const finish = () => {
    origin = flight = undefined;
    container.removeAttribute("data-moving");
  };
  let hero: OrthographicCamera;
  let position: Vector3;
  let target: Vector3;
  let shadowFrame: Pick<CampusPose, "target" | "span">;
  // One entry per visited asset, owned by this viewer alone.
  const visited = new Map<CampusView["zone"], Group>();
  let detail: { base: Object3D; model: Group } | undefined;
  let pending:
    | {
      zone: string;
      abort: AbortController;
      report: Report;
      ready: Promise<void>;
    }
    | undefined;
  renderer.setClearColor(0, 0);
  canvas.setAttribute("aria-hidden", "true");

  const lost = () => {
    if (!disposed && !signal.aborted) onLoss();
  };
  const updatePins = () => {
    if (walk || !pins.length || !model || !controls) return;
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
  const render = (lens: typeof camera, aim = controls!.target) => {
    if (key.shadow.needsUpdate) {
      frameShadows(key, shadowFrame, detail && stop ? view : undefined);
    }
    // Keep the subject crisp as the dolly changes distance during a flight.
    const distance = lens.position.distanceTo(aim);
    haze.near = distance + 10;
    haze.far = haze.near + Math.max(520, distance * 1.8);
    renderer.render(scene, lens);
  };
  const draw = (now: number) => {
    frame = 0;
    if (disposed || document.hidden) return;
    // Captions can resize the stage between the click and the first frame.
    // Use the final layout now, before ResizeObserver would force a redraw.
    if (origin) {
      project();
      flight = fly(origin, framing(camera, walk?.aim ?? controls!.target), now);
      origin = undefined;
    }
    const next = motion.matches ? undefined : flight?.sample(
      now,
      canvas.clientWidth / Math.max(1, canvas.clientHeight),
    );
    if (walk && !next) {
      if (flight) finish();
      walk.enable();
      const dt = lastWalkFrame === undefined ? 0 : now - lastWalkFrame;
      if (dt > 0) quality.sample(dt);
      const moving = walk.advance(dt / 1000);
      resize();
      render(camera, walk.aim);
      if (moving) {
        lastWalkFrame = now;
        schedule();
      } else pauseWalk();
      return;
    }
    resize(!!next);
    if (next) render(next, flight!.current.aim);
    else render(camera);
    if (next) schedule();
    else {
      finish();
      updatePins();
    }
  };
  const schedule = () => {
    cancelAnimationFrame(pinFrame);
    if (frame || disposed || document.hidden) return;
    frame = requestAnimationFrame(draw);
  };
  // Work from the projected anchor, never an edge arrow: zooming toward a
  // distant arrow should not pull the camera across the campus.
  let zoomTimer: number | undefined;
  let focusPoint: { x: number; y: number } | undefined;
  const onWheel = (event: WheelEvent) => {
    if (walk) return;
    focusPoint = { x: event.clientX, y: event.clientY };
  };
  // The canvas and pins share a gesture surface. Let a tap finish on its
  // original button while OrbitControls tracks both pointers on the document.
  const releaseButton = (event: PointerEvent) => {
    if (
      event.target instanceof Element &&
      event.target.closest("button") &&
      container.hasPointerCapture(event.pointerId)
    ) {
      container.releasePointerCapture(event.pointerId);
    }
  };
  const onPinch = ({ touches }: TouchEvent) => {
    if (walk || touches.length !== 2) return;
    const [a, b] = touches;
    focusPoint = {
      x: (a.clientX + b.clientX) / 2,
      y: (a.clientY + b.clientY) / 2,
    };
  };
  const nearestPin = () => {
    const rect = canvas.getBoundingClientRect();
    const x = focusPoint ? focusPoint.x - rect.left : rect.width / 2;
    const y = focusPoint ? focusPoint.y - rect.top : rect.height / 2;
    const screen = new Vector3();
    let nearest: string | undefined;
    let distance = Math.max(80, Math.min(rect.width, rect.height) * 0.45);
    for (const pin of pins) {
      // Zoom only into the next level, never sideways to a nearby stop.
      if (pin.area !== area || pin.parent !== stop?.id) continue;
      screen.set(...pin.anchor).project(camera);
      if (
        Math.abs(screen.x) > 1 ||
        Math.abs(screen.y) > 1 ||
        Math.abs(screen.z) > 1
      ) {
        continue;
      }
      const d = Math.hypot(
        ((1 + screen.x) * rect.width) / 2 - x,
        ((1 - screen.y) * rect.height) / 2 - y,
      );
      if (d < distance) {
        distance = d;
        nearest = pin.id;
      }
    }
    return nearest;
  };
  const magnification = () => {
    if (camera instanceof OrthographicCamera) {
      return camera.zoom / (view ? 1 : hero.zoom);
    }
    // Close-ups cannot pull back through walls. Treat their safe outer
    // dolly limit as the same exit threshold as an aerial view.
    const distance = controls!.getDistance();
    return distance >= controls!.maxDistance - 1e-6
      ? ZOOM_MIN
      : Math.hypot(...view!.offset) / distance;
  };
  const settleZoom = (inward: boolean) => {
    window.clearTimeout(zoomTimer);
    zoomTimer = window.setTimeout(() => {
      zoomTimer = undefined;
      if (disposed || document.hidden || !controls || walk) return;
      const scale = magnification();
      if (inward !== scale > 1) return;
      const name = zoomDestination(
        scale,
        area,
        stop,
        inward ? nearestPin() : undefined,
      );
      if (name) onNavigate(name);
    }, 160);
  };
  const onVisibility = () => {
    if (document.hidden) {
      hiddenAt = performance.now();
      cancelAnimationFrame(frame);
      frame = 0;
      pauseWalk();
    } else {
      if (hiddenAt !== undefined) flight?.delay(performance.now() - hiddenAt);
      hiddenAt = undefined;
      schedule();
    }
  };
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
      Math.min(
        controls.maxPolarAngle,
        spherical.phi + (pitchDegrees * Math.PI) / 180,
      ),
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
        Math.max(
          controls.minDistance,
          Math.min(controls.maxDistance, offset.length() / factor),
        ),
      );
      camera.position.copy(controls.target).add(offset);
    } else {
      camera.zoom = Math.max(
        controls.minZoom,
        Math.min(controls.maxZoom, camera.zoom * factor),
      );
    }
    camera.updateProjectionMatrix();
    controls.update();
    focusPoint = undefined;
    settleZoom(factor > 1);
    schedule();
  };
  const reset = () => {
    if (disposed) return;
    releaseDetails();
    area = stop = undefined;
    setCamera();
    onReset();
  };
  const onKey = (event: KeyboardEvent) => {
    if (walk || event.ctrlKey || event.metaKey || event.altKey) return;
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
    const aspect = Math.max(1, canvas.clientWidth) /
      Math.max(1, canvas.clientHeight);
    if (walk) return walk.project(aspect);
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
  let lastWidth = 0,
    lastHeight = 0,
    lastRatio = 0;
  const resize = (moving = false) => {
    const width = Math.max(1, canvas.clientWidth);
    const height = Math.max(1, canvas.clientHeight);
    const ratio = Math.min(
      devicePixelRatio,
      walk && !moving
        ? quality.ratio()
        : moving && campus === "guiyang"
        ? 1.25
        : 2,
      Math.sqrt(2_500_000 / (width * height)),
    );
    if (width === lastWidth && height === lastHeight && ratio === lastRatio) {
      return false;
    }
    lastWidth = width;
    lastHeight = height;
    lastRatio = ratio;
    project();
    if (renderer.getPixelRatio() !== ratio) renderer.setPixelRatio(ratio);
    // CSS sizes the canvas; the stage reserves room for the overlaid controls.
    renderer.setSize(width, height, false);
    return true;
  };

  const setCamera = (next?: CampusPose) => {
    window.clearTimeout(zoomTimer);
    zoomTimer = undefined;
    focusPoint = undefined;
    const initial = !controls;
    if (controls && !motion.matches) {
      origin = origin ?? flight?.current ??
        framing(camera, walk?.aim ?? controls.target);
      flight = undefined;
      container.setAttribute("data-moving", "");
    } else finish();
    clearWalk();
    controls?.dispose();
    if (detail) key.shadow.needsUpdate = true;
    view = next;
    camera = next?.perspective ? closeup : overview;
    const aim = next ? new Vector3(...next.target) : target;
    camera.position.copy(
      next ? new Vector3(...next.offset).add(aim) : position,
    );
    camera.zoom = next ? 1 : hero.zoom;
    const offset = camera.position.clone().sub(aim);
    const { phi, theta, radius } = new Spherical().setFromVector3(offset);
    container.removeEventListener("pointerdown", releaseButton);
    controls = new OrbitControls(camera, container);
    container.addEventListener("pointerdown", releaseButton);
    controls.target.copy(aim);
    controls.enablePan = false;
    controls.zoomToCursor = !stop ||
      (!stop.parent &&
        !next?.perspective &&
        pins.some((pin) => pin.parent === stop?.id));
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
      controls.minPolarAngle = phi - (next.pitchLimit ?? 40) * degree;
      controls.maxPolarAngle = phi + 2 * degree;
      controls.minDistance = radius * 0.5;
      controls.maxDistance = radius * 1.1;
    } else {
      controls.minPolarAngle = Math.min(0.3, phi);
      controls.maxPolarAngle = Math.max(phi, 1.35);
    }
    controls.update();
    let startScale: number | undefined;
    controls.addEventListener("start", () => {
      // OrbitControls starts again when a pinch drops to one finger.
      startScale ??= magnification();
      window.clearTimeout(zoomTimer);
      if (!flight && !origin) return;
      finish();
      schedule();
    });
    controls.addEventListener("end", () => {
      const end = magnification();
      // Keep extending the debounce even after a long wheel gesture hits
      // the zoom clamp. Never recreate controls under an active pinch.
      if (startScale !== undefined && Math.abs(end - startScale) > 1e-6) {
        settleZoom(end > startScale);
      } else if (zoomTimer !== undefined) {
        settleZoom(end > 1);
      }
      startScale = undefined;
    });
    controls.addEventListener("change", schedule);
    if (!initial) {
      project();
      if (motion.matches && pending && !frame) {
        // Without a flight a fast transfer would briefly flash the coarse
        // facade. Give it one frame to arrive before drawing that fallback.
        frame = requestAnimationFrame(() => {
          frame = 0;
          schedule();
        });
      } else schedule();
    }
    container.toggleAttribute("data-perspective", !!next?.perspective);
  };

  const startWalk = (point: GroundPoint) => {
    if (
      !controls || walk || campus !== "guiyang" || stop?.zone !== "plaza" ||
      !detail || !onPlaza(point)
    ) return false;
    window.clearTimeout(zoomTimer);
    if (!motion.matches) {
      origin = origin ?? flight?.current ?? framing(camera, controls.target);
      flight = undefined;
      container.setAttribute("data-moving", "");
    } else finish();
    controls.enabled = false;
    container.dataset.walkState = "landing";
    container.setAttribute("data-perspective", "");
    walk = plazaWalk(container, canvas, point, events, schedule);
    camera = walk.camera;
    key.shadow.needsUpdate = true;
    schedule();
    return true;
  };
  const endWalk = () => {
    if (!walk) return;
    const { x, z } = walk.camera.position;
    setCamera({
      target: [x, plazaFloor, z],
      offset: [-1.8, 85, 48],
      span: 88,
      minHeight: 64,
    });
    container.focus({ preventScroll: true });
  };

  const clearZone = () => {
    pending?.abort.abort();
    pending = undefined;
    if (detail) {
      detail.base.visible = true;
      detail.model.removeFromParent();
      detail = undefined;
      key.shadow.needsUpdate = true;
    }
  };

  const releaseDetails = () => {
    clearZone();
    for (const group of visited.values()) releaseModel(group);
    visited.clear();
  };

  const focus = async (
    next: CampusView,
    report: Report,
    waitForDetail = false,
  ) => {
    signal.throwIfAborted();
    if (disposed) throw new DOMException("Viewer closed", "AbortError");
    const base = model?.getObjectByName("zone_" + next.zone);
    if (!base) throw new Error("Missing campus zone");
    area = next.area;
    stop = next;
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
    const show = (group: Group) => {
      detail = { base, model: group };
      base.visible = false;
      scene.add(group);
      key.shadow.needsUpdate = true;
      try {
        // During a flight only draw() knows the interpolated pose. Submitting
        // the destination here could flash it before the flight starts.
        if (origin || flight) {
          schedule();
        } else {
          // A quick response can beat the scheduled simplified view. Draw
          // once, then place pins after React adds the detail controls.
          cancelAnimationFrame(frame);
          frame = 0;
          resize();
          render(camera);
          cancelAnimationFrame(pinFrame);
          pinFrame = requestAnimationFrame(updatePins);
        }
      } catch (error) {
        visited.delete(next.zone);
        clearZone();
        releaseModel(group);
        schedule();
        throw error;
      }
    };
    const cached = visited.get(next.zone);
    if (cached) {
      setCamera(next);
      show(cached);
      return;
    }
    const abort = new AbortController();
    const load = async () => {
      const progress: Report = (p) => pending?.report(p);
      const { scene: group } = await loadModel(
        next.url,
        abort.signal,
        progress,
      );
      if (
        abort.signal.aborted ||
        !group.getObjectByName("detail_" + next.zone)
      ) {
        releaseModel(group);
        abort.signal.throwIfAborted();
        throw new Error("Unexpected campus detail");
      }
      show(group);
      visited.set(next.zone, group);
    };
    pending = { zone: next.zone, abort, report, ready: Promise.resolve() };
    try {
      pending.ready = load();
      // Hold the chosen view during a walk download. Flying to the fountain
      // first would take a slow connection past the selected landing point.
      if (waitForDetail) window.clearTimeout(zoomTimer);
      else setCamera(next);
      await pending.ready;
    } finally {
      if (pending?.abort === abort) {
        pending = undefined;
        if (waitForDetail && stop === next) setCamera(next);
      }
    }
  };

  const onAbort = () => void dispose();
  const dispose = async () => {
    if (disposed) return;
    disposed = true;
    clearWalk();
    window.clearTimeout(zoomTimer);
    container.removeEventListener("wheel", onWheel, true);
    container.removeEventListener("touchmove", onPinch);
    container.removeEventListener("pointerdown", releaseButton);
    finish();
    container.removeAttribute("data-perspective");
    cancelAnimationFrame(frame);
    cancelAnimationFrame(pinFrame);
    observer?.disconnect();
    document.removeEventListener("visibilitychange", onVisibility);
    container.removeEventListener("keydown", onKey);
    canvas.removeEventListener("webglcontextlost", lost);
    controls?.dispose();
    canvas.remove();
    signal.removeEventListener("abort", onAbort);
    releaseDetails();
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
    // A failed backend must not strand a concurrently decoded scene, or vice versa.
    const [backend, result] = await Promise.allSettled([
      renderer.init(),
      loadModel(overviewSource, signal, onProgress),
    ]);
    if (result.status === "rejected") throw result.reason;
    const decoded = result.value;
    model = decoded.scene;
    signal.throwIfAborted();
    if (backend.status === "rejected") throw new GraphicsUnavailable();
    renderer.onDeviceLost = lost;
    canvas.addEventListener("webglcontextlost", lost);
    // Earlier single-file exports share the hero camera name but use an
    // incompatible world scale. Never frame those with the new close-ups.
    if (
      zoneSets[campus].some(
        (zone) => !decoded.scene.getObjectByName("zone_" + zone),
      )
    ) {
      throw new Error("Incompatible campus overview");
    }
    const authored = decoded.cameras.find(
      (item) => item.name === "Hero_Camera",
    );
    if (!(authored instanceof OrthographicCamera)) {
      throw new Error("Missing authored camera");
    }
    hero = authored;
    // The clip starts and ends on the poster pose; sample it for the Reset pose.
    const clip = decoded.animations.find(
      (item) => item.name === "Hero_Orbit_4s",
    );
    if (clip) {
      new AnimationMixer(model).clipAction(clip).play().getMixer().setTime(0);
    }
    model.updateMatrixWorld(true);
    position = hero.getWorldPosition(new Vector3());
    const forward = hero.getWorldDirection(new Vector3());
    // Orbit around the point on the view ray nearest the model's centre.
    const center = new Box3().setFromObject(model).getCenter(new Vector3());
    target = position
      .clone()
      .addScaledVector(forward, center.clone().sub(position).dot(forward));
    shadowFrame = campus === "guiyang"
      ? { target: [350, 0, 320], span: 855 }
      : { target: [center.x, 0, center.z], span: hero.right - hero.left };
    overview.near = hero.near;
    overview.far = hero.far;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFShadowMap;
    key.castShadow = true;
    const compact = container.clientWidth <= 640;
    const size = compact ? 1024 : 2048;
    key.shadow.mapSize.set(size, size);
    key.shadow.intensity = 0.86;
    key.shadow.radius = compact ? 0.75 : 1.5;
    key.shadow.autoUpdate = false;
    key.shadow.needsUpdate = true;
    scene.add(
      model,
      new HemisphereLight(0xc5e3ff, 0xffdbd0, 1.72),
      key,
      key.target,
    );
    container.append(canvas);
    setCamera();
    resize();
    render(camera);
    updatePins();
    signal.throwIfAborted();
    canvas.dataset.backend =
      "isWebGPUBackend" in renderer.backend && renderer.backend.isWebGPUBackend
        ? "webgpu"
        : "webgl";
    if (campus === "guiyang") {
      bindPlazaLanding(container, canvas, signal, (ndc) => {
        if (disposed || walk || pending || flight || origin) return;
        const point = pickPlaza(camera, ndc, scene);
        if (point) events.land(point);
        else if (stop?.zone === "plaza") events.hint("boundary");
      });
    }
    container.addEventListener("keydown", onKey);
    container.addEventListener("wheel", onWheel, {
      capture: true,
      passive: true,
    });
    container.addEventListener("touchmove", onPinch, { passive: true });
    observer = new ResizeObserver(() => {
      if (!frame && resize()) schedule();
    });
    observer.observe(container);
    document.addEventListener("visibilitychange", onVisibility);
    signal.addEventListener("abort", onAbort, { once: true });
    return {
      focus,
      startWalk,
      endWalk,
      toggleLock: () => walk?.toggleLock(),
      setQuality(q) {
        quality.select(q);
        schedule();
      },
      survey(region, pose) {
        // Always survey the same lightweight geometry, even one level up
        // from a landmark. Detached details remain cached for the return trip.
        clearZone();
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
