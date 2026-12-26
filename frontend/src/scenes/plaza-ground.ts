export type GroundPoint = { x: number; z: number };

// Match _square_frame in guanshanhu/architecture.py. The walking camera
// faces local -Z, so its Y rotation has the opposite sign to the plan angle.
const origin = { x: 291, z: 458 };
const angle = 0.035;
const c = Math.cos(angle);
const s = Math.sin(angle);
export const plazaHeading = -angle;
export const eyeHeight = 1.65;
// square.py places the grid and diamond inlays above the slab (up to
// 0.211). Use the slab surface throughout to keep the camera level.
export const plazaFloor = 0.12;

// Keep the entire trial convex: every pair of valid points has a clear
// straight path. Leave clearance to the stone books (|x| = 20.96), lower
// stair and flower pots (z = 23.02), and pool.py's bank slope (z = 59.2).
const halfWidth = 20.5;
const north = 23.6;
const south = 58.6;

function world(x: number, z: number): GroundPoint {
  return { x: origin.x + c * x - s * z, z: origin.z + s * x + c * z };
}

function local(point: GroundPoint): GroundPoint {
  const dx = point.x - origin.x;
  const dz = point.z - origin.z;
  return { x: c * dx + s * dz, z: c * dz - s * dx };
}

export const plazaStart = world(0, 46.8);

export function onPlaza(point: GroundPoint): boolean {
  const { x, z } = local(point);
  // A point slid to an edge must survive a local/world round trip.
  const epsilon = 1e-9;
  return Math.abs(x) <= halfWidth + epsilon && z >= north - epsilon &&
    z <= south + epsilon;
}

export function slideOnPlaza(from: GroundPoint, to: GroundPoint): GroundPoint {
  const { x, z } = local(to);
  if (!Number.isFinite(x) || !Number.isFinite(z)) return from;
  return world(
    Math.max(-halfWidth, Math.min(halfWidth, x)),
    Math.max(north, Math.min(south, z)),
  );
}

// Normalized coordinates for the small map. North is the Yiqun side.
export function plazaMap(point: GroundPoint) {
  const { x, z } = local(point);
  return {
    u: (x + halfWidth) / (2 * halfWidth),
    v: (z - north) / (south - north),
  };
}
