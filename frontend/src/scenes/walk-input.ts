type WalkHooks = {
  wake: () => void;
  look: (dx: number, dy: number) => void;
  tap: (clientX: number, clientY: number) => void;
  locked: (active: boolean) => void;
  lockFailed: () => void;
  cancelTarget: () => void;
};

const walkKeys = new Set(["KeyW", "KeyA", "KeyS", "KeyD"]);
const viewKeys = new Set(["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"]);
const stickRadius = 28; // 96px track with a 40px thumb.
const deadZone = 4;
const tapSlop = 6;

/** Input only. The viewer advances movement on its own frame clock. */
export function bindWalkInput(
  container: HTMLElement,
  canvas: HTMLCanvasElement,
  hooks: WalkHooks,
) {
  const listeners = new AbortController();
  const options = { signal: listeners.signal };
  const keys = new Set<string>();
  let stick: {
    id: number;
    element: HTMLElement;
    centerX: number;
    centerY: number;
    x: number;
    y: number;
  } | undefined;
  let drag: {
    id: number;
    x: number;
    y: number;
    start: number;
    moved: boolean;
    canTap: boolean;
  } | undefined;

  const axis = (a: string, b: string) =>
    Number(keys.has(a)) - Number(keys.has(b));

  function axes() {
    const right = axis("KeyD", "KeyA") + (stick?.x ?? 0);
    const forward = axis("KeyW", "KeyS") - (stick?.y ?? 0);
    const scale = Math.max(1, Math.hypot(right, forward));
    return {
      forward: forward / scale,
      right: right / scale,
      turn: axis("ArrowRight", "ArrowLeft"),
      tilt: axis("ArrowUp", "ArrowDown"),
    };
  }

  const locked = () => document.pointerLockElement === canvas;
  function keyDown(event: KeyboardEvent) {
    if (event.target !== container && event.target !== canvas) return;
    if (event.code === "Escape" && locked()) {
      document.exitPointerLock();
      event.stopPropagation();
      return;
    }
    if (event.ctrlKey || event.metaKey || event.altKey || event.isComposing) {
      return;
    }
    if (!walkKeys.has(event.code) && !viewKeys.has(event.code)) return;
    event.preventDefault();
    if (event.repeat) return;
    keys.add(event.code);
    if (walkKeys.has(event.code)) hooks.cancelTarget();
    hooks.wake();
  }

  function steer({ clientX, clientY }: PointerEvent) {
    if (!stick) return;
    const x = clientX - stick.centerX;
    const y = clientY - stick.centerY;
    // Ignore small finger tremors on a resting thumb.
    const distance = Math.hypot(x, y);
    const scale = distance <= deadZone
      ? 0
      : 1 / Math.max(stickRadius, distance);
    stick.x = x * scale;
    stick.y = y * scale;
    stick.element.style.setProperty("--stick-x", `${stick.x * stickRadius}px`);
    stick.element.style.setProperty("--stick-y", `${stick.y * stickRadius}px`);
    hooks.wake();
  }

  function down(event: PointerEvent) {
    if (locked() || event.button !== 0 || !(event.target instanceof Element)) {
      return;
    }
    const element = event.target.closest<HTMLElement>("[data-walk-stick]");
    if (!element && event.target !== canvas) return;
    event.preventDefault();
    container.focus({ preventScroll: true });
    // Keep the two fingers independent, including when they cross the track.
    if (drag) drag.canTap = false;
    const { pointerId: id, clientX: x, clientY: y } = event;
    if (element && !stick) {
      element.setPointerCapture(id);
      const rect = element.getBoundingClientRect();
      stick = {
        id,
        element,
        centerX: rect.left + rect.width / 2,
        centerY: rect.top + rect.height / 2,
        x: 0,
        y: 0,
      };
      hooks.cancelTarget();
      steer(event);
    } else if (!element && !drag) {
      canvas.setPointerCapture(id);
      drag = { id, x, y, start: event.timeStamp, moved: false, canTap: !stick };
    }
  }

  function move(event: PointerEvent) {
    if (stick?.id === event.pointerId) return steer(event);
    if (drag?.id !== event.pointerId) return;
    const dx = event.clientX - drag.x;
    const dy = event.clientY - drag.y;
    if (!drag.moved && Math.hypot(dx, dy) <= tapSlop) return;
    drag.moved = true;
    drag.x = event.clientX;
    drag.y = event.clientY;
    hooks.look(dx, dy);
  }

  function release(id: number) {
    if (stick?.id === id) {
      const { element } = stick;
      stick = undefined;
      element.style.removeProperty("--stick-x");
      element.style.removeProperty("--stick-y");
      if (element.hasPointerCapture(id)) element.releasePointerCapture(id);
    }
    if (drag?.id === id) {
      drag = undefined;
      if (canvas.hasPointerCapture(id)) canvas.releasePointerCapture(id);
    }
  }

  function up(event: PointerEvent) {
    const tap = event.type === "pointerup" && drag?.id === event.pointerId &&
      drag.canTap && !drag.moved && event.timeStamp - drag.start < 500 &&
      Math.hypot(event.clientX - drag.x, event.clientY - drag.y) <= tapSlop;
    release(event.pointerId);
    if (tap) hooks.tap(event.clientX, event.clientY);
  }

  function clear() {
    keys.clear();
    if (stick) release(stick.id);
    if (drag) release(drag.id);
  }

  let requesting = false;
  function lockFailed() {
    if (!requesting || options.signal.aborted) return;
    requesting = false;
    hooks.lockFailed();
  }
  function toggleLock() {
    if (locked()) return document.exitPointerLock();
    if (requesting) return;
    container.focus({ preventScroll: true });
    requesting = true;
    try {
      // Older browsers only fire pointerlockchange / pointerlockerror.
      canvas.requestPointerLock()?.then(() => {
        if (options.signal.aborted && locked()) document.exitPointerLock();
      }, lockFailed);
    } catch {
      lockFailed();
    }
  }

  document.addEventListener("pointerlockchange", () => {
    requesting = false;
    clear();
    hooks.locked(locked());
  }, options);
  document.addEventListener("pointerlockerror", lockFailed, options);
  document.addEventListener("mousemove", (e) => {
    if (locked()) hooks.look(e.movementX, e.movementY);
  }, options);
  container.addEventListener("keydown", keyDown, options);
  container.addEventListener("keyup", (e) => keys.delete(e.code), options);
  container.addEventListener("pointerdown", down, options);
  container.addEventListener("pointermove", move, options);
  container.addEventListener("pointerup", up, options);
  container.addEventListener("pointercancel", up, options);
  container.addEventListener("lostpointercapture", up, options);
  container.addEventListener("blur", clear, options);
  window.addEventListener("blur", clear, options);
  document.addEventListener("visibilitychange", clear, options);

  return {
    axes,
    toggleLock,
    dispose() {
      listeners.abort();
      clear();
      if (locked()) document.exitPointerLock();
    },
  };
}
