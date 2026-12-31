import {
  Box3,
  Matrix4,
  Mesh,
  type Object3D,
  type OrthographicCamera,
  type PerspectiveCamera,
  Ray,
  Raycaster,
  Vector2,
  Vector3,
} from "three/webgpu";
import type { CampusPose, CampusView } from "./graphics";

// Walk both ways along each link. These connections follow the campus layout,
// independently of the numbered tour and model downloads.
const paths = [
  // The two campuses are separate graphs, including the two sculpture stops.
  [
    "yizhong-bridge",
    "bridge-deck",
    "old-gate",
    "tree-walk",
    "old-fountain",
    "old-main",
  ],
  [
    "old-gate",
    "yizhong-bridge",
    "promenade",
    "ribbon-block",
    "old-gate",
    "old-track",
  ],
  [
    "old-track",
    "old-pitch",
    "tree-walk",
    "old-track",
    "square-block",
    "left-wing",
    "old-main",
  ],
  [
    "left-wing",
    "old-fountain",
    "old-fruit",
    "old-main",
    "right-wing",
    "old-gym",
  ],
  [
    "old-fountain",
    "right-wing",
    "old-courts",
    "old-pool",
    "old-gym",
    "old-courts",
    "ribbon-block",
  ],
  ["entrance", "admin", "academy", "science", "music", "east", "basketball"],
  [
    "sport",
    "dezhong",
    "entrance",
    "courts",
    "senxun",
    "east",
    "south-courts",
    "basketball",
  ],
  ["dezhong", "admin", "courts", "science"],
  ["courts", "skybridge", "senxun"],
  ["music", "senxun"],
  ["science", "yucui", "library"],
  ["music", "zhuguang", "east"],
  ["library", "yiqi", "dezhong"],
  ["academy", "library", "west", "sport"],
  ["west", "history", "dining", "residences", "lake", "library"],
  ["history", "residences"],
  ["history", "campus-supermarket", "dining", "hall-3"],
  ["campus-supermarket", "hall-3"],
  ["residences", "changhong-boya", "clinic"],
  ["west", "dining"],
  [
    "music",
    "international-dining",
    "international",
    "international-life",
    "international-dining",
  ],
  ["international-dining", "intl-services", "international-life"],
  ["international-dining", "east"],
  ["basketball", "international"],
  [
    "admin",
    "plaza-flags",
    "spring-fruit",
    "nanming",
    "daxia-gate",
    "east-football",
    "east",
  ],
  ["nanming", "plaza-flags"],
  ["plaza-flags", "west-bike-shed", "nanming", "east-bike-shed", "plaza-flags"],
  ["admin", "yiqun-model", "yongxin", "academy"],
  ["yiqun-model", "bi-garden"],
  ["dezhong", "dezhong-arcade", "dezhong-study", "dezhong-lab", "dezhong"],
  ["courts", "qiyi-arcade", "badminton", "qiyi-study", "qiyi-lab", "courts"],
  ["senxun", "senxun-arcade", "senxun-study", "senxun-lab", "senxun"],
  ["academy", "bi-garden", "centenary-roots", "li-duanfen", "academy"],
  ["li-duanfen", "yongxin", "pavilion"],
  ["academy", "pavilion", "library", "centenary", "clinic", "lake"],
  [
    "international",
    "intl-gate",
    "hall-6",
    "hall-5",
    "international-dining",
    "hall-6",
  ],
  ["history", "history-wall", "mofan", "history"],
  ["history-wall", "clinic", "dining", "hall-2", "zhongshan-gate", "dorm-1"],
  ["west", "west-football", "west-flags", "daxia-gym", "pool", "gym", "sport"],
  ["sport", "daxia-gym", "west"],
  ["pool", "shiyuan-gate", "gym"],
  ["east-football", "basketball"],
  ["east", "east-extension", "basketball"],
  [
    "residences",
    "dorm-1",
    "dorm-2",
    "dorm-3",
    "dorm-4",
    "dorm-5",
    "dorm-6",
    "dorm-7",
    "lake",
  ],
  ["lake", "faculty-residence", "residences"],
  ["lake", "lakeside-sculpture", "faculty-residence"],
  ["dorm-4", "dorm-8", "dorm-9", "residences"],
  ["international-life", "dorm-10", "dorm-11", "international-life"],
];

export const neighbors = new Map<string, Set<string>>();
for (const path of paths) {
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1],
      b = path[i];
    if (!neighbors.has(a)) neighbors.set(a, new Set());
    if (!neighbors.has(b)) neighbors.set(b, new Set());
    neighbors.get(a)!.add(b);
    neighbors.get(b)!.add(a);
  }
}

type Anchor = CampusPose["target"];
type Camera = OrthographicCamera | PerspectiveCamera;

// Additional sight points for long buildings and playing fields. From ground
// level a side wing often enters the frame well before the roof centre.
const sights: Record<string, Anchor[]> = {
  admin: [
    [291, 6, 468],
    [315, 13, 468],
    [267, 13, 467],
    [291, 17, 448],
  ],
  dezhong: [
    [256, 9, 492],
    [254, 13, 503],
    [195, 11, 487],
    [226, 16, 531],
  ],
  courts: [
    [323, 9, 496],
    [324, 13, 511],
    [385, 12, 500],
    [353, 16, 540],
  ],
  senxun: [
    [421, 12, 504],
    [482, 12, 509],
    [474, 18, 467],
  ],
  academy: [
    [289, 8, 411],
    [277, 7, 416],
  ],
  science: [
    [318, 23, 399],
    [414, 14, 392],
    [400, 12, 399],
    [435, 10, 386],
  ],
  music: [
    [451, 16, 404],
    [463, 15, 428],
    [448, 12, 414],
    [444, 12, 407],
    [445, 21, 396],
  ],
  sport: [
    [122, 10, 360],
    [100, 10, 361],
    [122, 19, 384],
    [117, 23, 477],
  ],
  west: [
    [117, 1, 333],
    [117, 1, 211],
  ],
  history: [[111, 4, 180]],
  east: [
    [551, 1, 534],
    [551, 1, 440],
    [580, 1, 469],
    [523, 1, 452],
  ],
  dining: [
    [89, 13, 79],
    [92, 13, 132],
  ],
  basketball: [
    [594, 0, 469],
    [597, 0, 451],
  ],
  residences: [
    [177, 22, 88],
    [297, 22, 136],
  ],
  international: [
    [625, 13, 332],
    [624, 12, 379],
  ],
  "international-life": [
    [653, 20, 256],
    [624, 17, 308],
  ],
};

// Measure clockwise from screen-up on the ground plane. Projecting a point
// behind a perspective camera would reverse its direction. The orbit target
// is the centre of the compass, even when the camera looks straight ahead.
export function bearing(camera: Camera, aim: Vector3, [x, , z]: Anchor) {
  const yaw = Math.atan2(camera.position.x - aim.x, camera.position.z - aim.z);
  return yaw + Math.atan2(x - aim.x, aim.z - z);
}

// The generator emits nearby triangles together in indexed, static meshes.
// Skip whole runs before testing triangles. No per-frame geometry copies, and
// the index dies with the mesh on zone replacement or dialog close.
const run = 3 * 64;
const bounds = new WeakMap<Mesh, Box3[]>();

function occluder(mesh: Mesh) {
  const { index, attributes } = mesh.geometry;
  const position = attributes.position;
  const count = index?.count ?? position.count;
  const a = new Vector3(),
    b = new Vector3(),
    c = new Vector3(),
    hit = new Vector3();
  const vertex = (v: Vector3, i: number) =>
    v.fromBufferAttribute(position, index ? index.getX(i) : i);
  let boxes = bounds.get(mesh);
  if (!boxes) {
    boxes = [];
    for (let start = 0; start < count; start += run) {
      const box = new Box3();
      const end = Math.min(start + run, count);
      for (let i = start; i < end; i++) box.expandByPoint(vertex(a, i));
      boxes.push(box);
    }
    bounds.set(mesh, boxes);
  }
  const inverse = new Matrix4().copy(mesh.matrixWorld).invert();
  const local = new Ray();
  return (ray: Ray, end: Vector3) => {
    local.copy(ray).applyMatrix4(inverse);
    const far = local.origin.distanceToSquared(
      hit.copy(end).applyMatrix4(inverse),
    );
    for (let j = 0; j < boxes.length; j++) {
      if (!local.intersectsBox(boxes[j])) continue;
      const limit = Math.min((j + 1) * run, count);
      for (let i = j * run; i < limit; i += 3) {
        if (
          local.intersectTriangle(
            vertex(a, i),
            vertex(b, i + 1),
            vertex(c, i + 2),
            false,
            hit,
          ) &&
          local.origin.distanceToSquared(hit) < far
        ) {
          return true;
        }
      }
    }
    return false;
  };
}

export function sightline(camera: Camera, solids: Object3D[]) {
  const ray = new Raycaster();
  const ndc = new Vector2();
  const world = new Vector3(),
    point = new Vector3();
  const blockers: ReturnType<typeof occluder>[] = [];
  return (anchor: Anchor, landmark?: string) => {
    for (
      const sample of [
        anchor,
        ...(landmark ? (sights[landmark] ?? []) : []),
      ]
    ) {
      world.set(...sample);
      point.copy(world).project(camera);
      if (
        !(
          Math.abs(point.x) <= 1 &&
          Math.abs(point.y) <= 1 &&
          Math.abs(point.z) <= 1
        )
      ) {
        continue;
      }
      if (landmark) {
        if (!blockers.length) {
          for (const object of solids) {
            object.traverseVisible((child) => {
              // The solid crowns already occlude pins. Their flexible tips
              // must not make destinations flicker between dots and arrows.
              if (child instanceof Mesh && child.name !== "canopy_tips") {
                blockers.push(occluder(child));
              }
            });
          }
        }
        ray.setFromCamera(ndc.set(point.x, point.y), camera);
        // Allow for eaves and trim at the destination, but never mark a
        // building through the wall of another one.
        world.addScaledVector(ray.ray.direction, -1.5);
        if (blockers.some((blocked) => blocked(ray.ray, world))) continue;
      }
      return point;
    }
  };
}

export type PinBox = { x: number; y: number; w: number; h: number };

// Intersect the bearing with an inset rectangle. Slide along its perimeter
// when another control occupies the ideal spot, keeping the true arrow angle.
export function edgePosition(
  angle: number,
  width: number,
  height: number,
  occupied: PinBox[],
) {
  const dx = Math.sin(angle),
    dy = -Math.cos(angle);
  const padX = Math.max(26, Math.min(66, width * 0.105));
  const padY = Math.max(26, Math.min(50, height * 0.09));
  const reach = Math.min(
    (width / 2 - padX) / Math.abs(dx),
    (height / 2 - padY) / Math.abs(dy),
  );
  const left = width / 2 + dx * reach,
    top = height / 2 + dy * reach;
  let best: PinBox | undefined;
  let distance = Infinity;
  function consider(x: number, y: number) {
    let d = (x - left) ** 2 + (y - top) ** 2;
    if (
      d >= distance || x < 22 || y < 22 || x > width - 22 || y > height - 22
    ) {
      return;
    }
    if (
      occupied.some(
        (b) => Math.abs(b.x - x) < b.w + 25 && Math.abs(b.y - y) < b.h + 25,
      )
    ) {
      return;
    }
    // Prefer enough separation for a caption between two stacked controls.
    if (
      occupied.some(
        (b) => Math.abs(b.x - x) < b.w + 42 && Math.abs(b.y - y) < b.h + 58,
      )
    ) {
      d += 32 ** 2;
    }
    if (d >= distance) return;
    best = { x, y, w: 22, h: 22 };
    distance = d;
  }
  consider(left, top);
  if (distance > 0) {
    for (let x = 26; x <= width - 26; x += 8) {
      consider(x, padY);
      consider(x, height - padY);
    }
    for (let y = 26; y <= height - 26; y += 8) {
      consider(padX, y);
      consider(width - padX, y);
    }
  }
  return best;
}

// Area IDs can also be landmark IDs (east and west). Only a selected
// landmark may reveal its children, even if another stop links to them.
type Stop = Pick<CampusView, "id" | "parent" | "dorms">;
export function showPin(
  pin: Stop & { area?: string },
  area?: string,
  stop?: Stop,
) {
  if (!area) return !pin.area;
  if (!pin.area) return false;
  if (pin.parent) return pin.parent === stop?.id;
  if (!stop) return pin.area === area;
  // Keep the adjacent named destinations separate from the numbered roofs.
  if (stop.dorms) {
    return (
      (stop.id === "residences" &&
        (pin.id === "faculty-residence" || pin.id === "changhong-boya")) ||
      (stop.id === "international-life" && pin.id === "intl-services")
    );
  }
  return !stop.parent && !!neighbors.get(stop.id)?.has(pin.id);
}

// Each authored pose starts at 1×. A completed gesture can cross one
// boundary, so a long pinch cannot jump from the campus to a single room.
export function zoomDestination(
  scale: number,
  area: string | undefined,
  stop: Stop | undefined,
  nearest: string | undefined,
) {
  if (scale <= 0.75 && area) {
    if (!stop) return "overview";
    return stop.parent ?? "area-" + area;
  }
  if (scale >= 1.7 && !stop?.parent && nearest) {
    return area ? nearest : "area-" + nearest;
  }
}
