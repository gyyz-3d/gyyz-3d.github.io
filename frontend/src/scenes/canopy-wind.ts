import { DoubleSide, type Group, MeshLambertNodeMaterial } from "three/webgpu";
import { attribute, positionLocal, sin, uniform, vec3 } from "three/tsl";

const breezes = new WeakMap<Group, (time: number, force: number) => void>();

// One wind field for all of the detail's leaves. Position is already
// in campus metres. The branch joints and grass roots have zero flex.
export function canopyMaterial(root: Group) {
  const time = uniform(0), force = uniform(0);
  const phase = positionLocal.x.mul(.52).add(positionLocal.z.mul(.38));
  const gust = sin(time.mul(2.1).sub(phase));
  const flutter = sin(
    time.mul(5.3).add(positionLocal.y.mul(1.37)).sub(phase.mul(2.7)),
  );
  // The WebGPU backend requires 32-bit scalar attributes.
  const bend = attribute("flex", "float").mul(force);
  const material = new MeshLambertNodeMaterial({
    vertexColors: true,
    flatShading: true,
    side: DoubleSide,
  });
  material.positionNode = positionLocal.add(
    vec3(
      gust.mul(.093).add(flutter.mul(.026)),
      flutter.mul(.034),
      gust.mul(.062),
    ).mul(bend),
  );
  breezes.set(root, (t, f) => {
    time.value = t;
    force.value = f;
  });
  return material;
}

// A short gust settles after arrival. The envelope starts and ends at
// rest, so reopening a cached zone or reducing motion cannot leave a tilt.
export function swayCanopy(root: Group, elapsed = 3100) {
  const breeze = breezes.get(root);
  if (!breeze) return false;
  const progress = Math.min(1, Math.max(0, elapsed / 3100));
  breeze(elapsed / 1000, progress === 1 ? 0 : Math.sin(Math.PI * progress));
  return progress < 1;
}
