import {
  type Object3D,
  type OrthographicCamera,
  PerspectiveCamera,
  Plane,
  Raycaster,
  Vector2,
  Vector3,
} from "three/webgpu";
import {
  eyeHeight,
  type GroundPoint,
  onPlaza,
  plazaFloor,
  plazaHeading,
  plazaMap,
  slideOnPlaza,
} from "./plaza-ground";
import { bindWalkInput } from "./walk-input";

export type WalkHint = "boundary" | "lockFailed" | "slow";
export type WalkEvents = {
  land: (point: GroundPoint) => void;
  locked: (locked: boolean) => void;
  hint: (reason: WalkHint) => void;
};

const floor = new Plane(new Vector3(0, 1, 0), -plazaFloor);

// Picking the common slab keeps the grid, diamond and inlaid borders flat.
// A click through a roof, tree or wall must not land on the paving behind it.
export function pickPlaza(
  camera: OrthographicCamera | PerspectiveCamera,
  ndc: Vector2,
  scene?: Object3D,
) {
  const picker = new Raycaster();
  picker.setFromCamera(ndc, camera);
  const point = picker.ray.intersectPlane(floor, new Vector3());
  if (!point || !onPlaza(point)) return;
  if (scene) {
    const solids: Object3D[] = [];
    scene.traverseVisible((o) => {
      if (o.type === "Mesh") solids.push(o);
    });
    const [first] = picker.intersectObjects(solids, false);
    if (!first || first.point.y > 0.23 || !onPlaza(first.point)) return;
  }
  return { x: point.x, z: point.z };
}

function screenPoint(canvas: HTMLCanvasElement, x: number, y: number) {
  const rect = canvas.getBoundingClientRect();
  return new Vector2(
    2 * (x - rect.left) / rect.width - 1,
    1 - 2 * (y - rect.top) / rect.height,
  );
}

// Observe the whole gesture before OrbitControls releases pointer capture.
// Pin/button presses, drags and a pinch ending with one finger never land.
export function bindPlazaLanding(
  container: HTMLElement,
  canvas: HTMLCanvasElement,
  signal: AbortSignal,
  land: (ndc: Vector2) => void,
) {
  let press: PointerEvent | undefined;
  const options = { signal, capture: true };
  const cancel = () => {
    press = undefined;
  };
  container.addEventListener("pointerdown", (event) => {
    press = event.target === canvas && event.button === 0 && event.isPrimary &&
        !container.hasAttribute("data-walk-state") &&
        !container.hasAttribute("data-moving")
      ? event
      : undefined;
  }, options);
  container.addEventListener("pointermove", (event) => {
    if (
      press &&
      Math.hypot(event.clientX - press.clientX, event.clientY - press.clientY) >
        5
    ) cancel();
  }, options);
  container.addEventListener("pointercancel", cancel, options);
  container.addEventListener("pointerup", (event) => {
    const start = press;
    cancel();
    if (
      !start || start.pointerId !== event.pointerId ||
      event.timeStamp - start.timeStamp > 500 ||
      Math.hypot(event.clientX - start.clientX, event.clientY - start.clientY) >
        5
    ) return;
    const ndc = screenPoint(canvas, event.clientX, event.clientY);
    queueMicrotask(() => land(ndc));
  }, options);
}

export function plazaWalk(
  container: HTMLElement,
  canvas: HTMLCanvasElement,
  start: GroundPoint,
  events: WalkEvents,
  schedule: () => void,
) {
  const camera = new PerspectiveCamera(62, 1, 0.1, 2400);
  const aim = new Vector3();
  const eyeY = plazaFloor + eyeHeight;
  camera.position.set(start.x, eyeY, start.z);
  let yaw = plazaHeading;
  let pitch = 0.16;
  let destination: GroundPoint | undefined;
  let input: ReturnType<typeof bindWalkInput> | undefined;
  let atEdge = false;
  let looking = false;

  let marker: HTMLElement | null = null;
  function face() {
    if (input) marker ??= container.querySelector("[data-walk-position]");
    if (marker) {
      const { u, v } = plazaMap(camera.position);
      marker.style.left = u * 100 + "%";
      marker.style.top = v * 100 + "%";
      marker.style.rotate = (plazaHeading - yaw) + "rad";
    }
    camera.rotation.set(pitch, yaw, 0, "YXZ");
    camera.getWorldDirection(aim).multiplyScalar(12).add(camera.position);
  }
  function turn(dx: number, dy: number) {
    yaw -= dx;
    pitch = Math.max(-1.32, Math.min(1.32, pitch + dy));
  }
  function project(aspect: number) {
    camera.aspect = aspect;
    camera.fov = Math.min(78, Math.max(52, 72 / Math.sqrt(aspect)));
    camera.updateProjectionMatrix();
  }
  face();
  project(canvas.clientWidth / Math.max(1, canvas.clientHeight));

  function enable() {
    if (input) return;
    container.dataset.walkState = "walking";
    container.focus({ preventScroll: true });
    input = bindWalkInput(container, canvas, {
      wake: schedule,
      lockFailed: () => events.hint("lockFailed"),
      locked: events.locked,
      cancelTarget: () => {
        destination = undefined;
      },
      look(dx, dy) {
        const scale = 1.8 / Math.max(320, canvas.clientHeight);
        turn(dx * scale, -dy * scale);
        looking = true;
        schedule();
      },
      tap(x, y) {
        if (looking) face();
        destination = pickPlaza(camera, screenPoint(canvas, x, y));
        if (!destination) events.hint("boundary");
        schedule();
      },
    });
  }

  function advance(seconds: number) {
    if (!input) return false;
    const { forward, right, turn: pan, tilt } = input.axes();
    if (pan || tilt) turn(pan * seconds * 1.7, tilt * seconds * 1.25);
    const here = camera.position;
    const step = Math.min(seconds, 0.1) * 2.6;
    if (forward || right) {
      destination = undefined;
      const c = Math.cos(yaw), s = Math.sin(yaw);
      const next = {
        x: here.x + (right * c - forward * s) * step,
        z: here.z - (right * s + forward * c) * step,
      };
      const edge = !onPlaza(next);
      if (edge && !atEdge) events.hint("boundary");
      atEdge = edge;
      const p = slideOnPlaza(here, next);
      here.set(p.x, eyeY, p.z);
    } else if (destination) {
      const { x, z } = destination;
      const distance = Math.hypot(x - here.x, z - here.z);
      if (distance <= step) {
        here.set(x, eyeY, z);
        destination = undefined;
      } else {
        here.x += (x - here.x) * step / distance;
        here.z += (z - here.z) * step / distance;
      }
    } else atEdge = false;
    face();
    // Include continuous drag and pointer-lock turns in quality sampling.
    const active =
      !!(forward || right || pan || tilt || destination || looking);
    looking = false;
    return active;
  }

  return {
    camera,
    aim,
    project,
    enable,
    advance,
    toggleLock: () => input?.toggleLock(),
    dispose() {
      input?.dispose();
      container.removeAttribute("data-walk-state");
    },
  };
}
