import {
  OrthographicCamera,
  PerspectiveCamera,
  Spherical,
  Vector3,
} from "three/webgpu";

type Camera = OrthographicCamera | PerspectiveCamera;

// Describe both lenses by the height visible at the focus plane. A parallel
// projection has zero divergence, regardless of its distance to the target.
export function framing(camera: Camera, aim: Vector3) {
  const spherical = new Spherical().setFromVector3(
    camera.position.clone().sub(aim),
  );
  const divergence = camera instanceof PerspectiveCamera
    ? (2 * Math.tan((camera.fov * Math.PI) / 360)) / camera.zoom
    : 0;
  const height = camera instanceof OrthographicCamera
    ? (camera.top - camera.bottom) / camera.zoom
    : divergence * spherical.radius;
  return {
    aim: aim.clone(),
    theta: spherical.theta,
    phi: spherical.phi,
    height,
    divergence,
  };
}

type Frame = ReturnType<typeof framing>;
function perspectiveEye({ height, divergence, phi, theta, aim }: Frame) {
  return new Vector3()
    .setFromSpherical(new Spherical(height / divergence, phi, theta))
    .add(aim);
}

const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const ease = (t: number) => t * t * (3 - 2 * t);

// A temporary camera leaves OrbitControls attached to the exact destination.
// Lift out of a courtyard before travelling sideways, then descend on the
// subject. Repeated selections start at the last frame actually displayed.
export function fly(from: Frame, to: Frame, start = performance.now()) {
  const travel = from.aim.distanceTo(to.aim);
  const ground = from.divergence > 0 || to.divergence > 0;
  // The courtside and railing cameras face the same hoop from opposite sides.
  // Check eye positions as well as targets before choosing a short orbit.
  const lift = ground &&
    (travel > 12 ||
      !from.divergence ||
      !to.divergence ||
      perspectiveEye(from).distanceTo(perspectiveEye(to)) > 12);
  const camera = ground ? new PerspectiveCamera() : new OrthographicCamera();
  const yaw = to.theta - from.theta;
  const turn = Math.atan2(Math.sin(yaw), Math.cos(yaw));
  const duration = lift ? 650 : travel < 12 ? 340 : 520;
  let current = from;

  return {
    delay(ms: number) {
      start += ms;
    },
    get current() {
      return current;
    },
    sample(now: number, aspect: number) {
      const raw = Math.max(0, (now - start) / duration);
      if (raw >= 1) return;
      const t = ease(raw);
      const startMove = lift && from.divergence ? 0.23 : 0;
      const endMove = lift && to.divergence ? 0.77 : 1;
      const move = ease(
        Math.max(0, Math.min(1, (raw - startMove) / (endMove - startMove))),
      );
      const arc = lift ? Math.sin(raw * Math.PI) ** 2 : 0;
      const height =
        Math.exp(mix(Math.log(from.height), Math.log(to.height), t)) +
        arc * travel * 0.48;
      const aim = from.aim.clone().lerp(to.aim, move);
      const theta = from.theta + turn * move;
      let phi = mix(from.phi, to.phi, t);
      let divergence = mix(from.divergence, to.divergence, t);
      let radius = 1100;
      if (camera instanceof PerspectiveCamera) {
        // Limit the virtual dolly distance near the orthographic endpoint.
        radius = Math.min(16000, height / Math.max(0.001, divergence));
        if (lift) {
          // Move vertically in the clear space above each authored viewpoint.
          // Widening the lens must never push the eye back through a facade.
          const r0 = from.divergence ? from.height / from.divergence : radius;
          const r1 = to.divergence ? to.height / to.divergence : radius;
          const horizontal = mix(
            r0 * Math.sin(from.phi),
            r1 * Math.sin(to.phi),
            move,
          );
          const vertical =
            mix(r0 * Math.cos(from.phi), r1 * Math.cos(to.phi), move) +
            arc * Math.max(68, travel * 0.65);
          radius = Math.hypot(horizontal, vertical);
          phi = Math.atan2(horizontal, vertical);
          divergence = height / radius;
        }
        camera.fov = (360 / Math.PI) * Math.atan(height / (2 * radius));
        camera.aspect = aspect;
      } else {
        camera.top = height / 2;
        camera.bottom = -camera.top;
        camera.right = camera.top * aspect;
        camera.left = -camera.right;
      }
      current = { aim, theta, phi, height, divergence };
      camera.near = Math.max(0.1, radius - 1040);
      camera.far = radius + 1040;
      camera.position
        .setFromSpherical(new Spherical(radius, phi, theta))
        .add(aim);
      camera.lookAt(aim);
      camera.updateProjectionMatrix();
      return camera;
    },
  };
}
