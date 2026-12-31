import {
  BufferAttribute,
  BufferGeometry,
  Color,
  type Group,
  Mesh,
  Vector3,
} from "three/webgpu";
import { type Crown, readCrowns } from "./campus-crowns";

const bark = new Color(0x725239);

// The two authored groves already have individual shoot anchors. Their
// wind uses the same material, but never add another set of leaves there.
export function addCampusFoliage(root: Group) {
  root.updateMatrixWorld(true);
  for (const zone of root.children) {
    const detail = zone.name.startsWith("detail_");
    if (
      zone.userData.sprays ||
      !detail && zone.name !== "base" && !zone.name.startsWith("zone_")
    ) continue;
    const crowns: Crown[] = [];
    zone.traverse((part) => {
      if (part instanceof Mesh) {
        for (const crown of readCrowns(part)) {
          if (detail || crown.r > .65) crowns.push(crown);
        }
      }
    });
    if (!crowns.length) continue;
    const mesh = new Mesh(foliageGeometry(crowns, detail));
    mesh.name = "canopy_tips";
    // Inherit the visibility of the source zone, cancel only its glTF
    // quantisation. All batches, including multi-primitive zones, use metres.
    mesh.matrixAutoUpdate = false;
    mesh.matrix.copy(zone.matrix).invert();
    zone.add(mesh);
  }
}

function foliageGeometry(crowns: Crown[], detail: boolean) {
  const positions: number[] = [],
    colors: number[] = [],
    faces: number[] = [],
    flex: number[] = [];
  function point(
    x: number,
    y: number,
    z: number,
    tone: Color,
    value: number,
    warm: number,
    bend: number,
  ) {
    positions.push(x, y, z);
    colors.push(
      Math.min(255, Math.round(tone.r * value + warm)),
      Math.min(255, Math.round(tone.g * value + warm * .93)),
      Math.min(255, Math.round(tone.b * value + warm * .35)),
    );
    if (detail) flex.push(bend);
    return positions.length / 3 - 1;
  }

  // Taper each limb through the crook into two diverging shoots. Only
  // Mesh.tree's primary crowns have a known trunk directly underneath.
  function branch(a: Vector3, b: Vector3, width: number) {
    const start = positions.length / 3;
    const direction = b.clone().sub(a).normalize();
    const u = new Vector3(direction.y, -direction.x, 0).normalize();
    const v = new Vector3().crossVectors(u, direction);
    for (let i = 0; i < 3; i++) {
      const angle = i * Math.PI * 2 / 3;
      const offset = u.clone().multiplyScalar(width * Math.cos(angle))
        .addScaledVector(v, width * Math.sin(angle));
      point(
        a.x + offset.x,
        a.y + offset.y,
        a.z + offset.z,
        bark,
        150 + 25 * i,
        0,
        0,
      );
      point(
        b.x + .55 * offset.x,
        b.y + .55 * offset.y,
        b.z + .55 * offset.z,
        bark,
        200 + 30 * i,
        0,
        0,
      );
      const j = start + i * 2, k = start + (i + 1) % 3 * 2;
      faces.push(j, j + 1, k, k, j + 1, k + 1);
    }
  }

  for (const { center, rim, r, h, tone, trunk, pine, kind } of crowns) {
    const { x, y, z } = center;
    const phase = x * 3.32 + z * 1.71;
    const needle = kind === "needle", bloom = kind === "flower";
    const gold = kind === "gold", maple = kind === "maple";
    const small = r < 1.02;
    const bend = Math.min(1, r * .75);
    // One shaded and one sunlit tier on the same core. Leave gaps
    // between the fans to expose the shaded slopes and the branches.
    const fan = (
      cx: number,
      cy: number,
      cz: number,
      span: number,
      angle: number,
      light: number,
    ) => {
      const count = !detail ? 5 : small ? 6 : needle || maple ? 10 : 8;
      const peak = span * (needle ? .75 : gold ? .38 : .24);
      const hub = point(cx, cy + peak, cz, tone, light * 1.21, 22, bend * .47);
      for (let j = 0; j < count; j++) {
        const a = angle + j * Math.PI * 2 / count;
        const notch = detail && j % 2 === 1;
        const wave = Math.sin(a * 3 + cx + cz);
        const curl = Math.cos(a * 2.24 + cy * 1.1);
        const length = span * (1 + .22 * wave) *
          (notch ? (maple || needle ? .48 : gold ? .72 : .67) : 1);
        const drop = length * ((needle ? .51 : bloom ? .14 : gold ? .24 : .37) +
          .25 * wave + .17 * curl - (notch ? .27 : 0));
        const u = cx + Math.cos(a) * length, v = cz + Math.sin(a) * length;
        point(
          u,
          cy - drop,
          v,
          tone,
          light * (notch ? .71 : .94 + .14 * curl),
          notch ? 1 : 17 + wave * 14,
          bend * (notch ? .59 : 1),
        );
        const end = hub + 1 + j;
        faces.push(hub, hub + 1 + (j + 1) % count, end);
      }
    };

    // A staggered upper skirt breaks the straight outline of each
    // conifer cone. Broad leaves sit farther out on the exposed rim.
    const large = detail && !small;
    const count = large
      ? (trunk ? rim.length : 4)
      : detail
      ? (r < .43 ? 1 : 2)
      : 2;
    for (let i = 0; i < count; i++) {
      const p = rim[Math.floor(i * rim.length / count)];
      const a = Math.atan2(p.z - z, p.x - x);
      const wave = Math.sin(phase + 2.4 * i);
      const t = pine ? .76 : .83;
      const span = r * ((large ? .52 : .54) + wave * .082);
      fan(
        x + (p.x - x) * t,
        p.y + r * (.14 + .16 * wave),
        z + (p.z - z) * t,
        span,
        a,
        231 + wave * 24,
      );
      if (large && i % 2 === 0) {
        const b = a + .53;
        const spread = r * (.72 + wave * .15);
        fan(
          x + Math.cos(b) * spread,
          y - h * (.17 + .06 * wave),
          z + Math.sin(b) * spread,
          span * .93,
          b,
          169 + wave * 20,
        );
      }
    }
    if (large || pine) {
      fan(
        x - r * .12,
        y + h * (pine ? .06 : .39),
        z,
        r * (pine ? .72 : .6),
        phase,
        260,
      );
    }
    if (!trunk || !detail) continue;
    for (let i = 0; i < 4; i++) {
      const a = phase + 2.4 * i;
      const joint = (t: number, level: number, yaw = 0) =>
        new Vector3(
          x + r * t * Math.cos(a + yaw),
          y + h * level,
          z + r * t * Math.sin(a + yaw),
        );
      const root = joint(0, -.64 + i * .042);
      const knee = joint(.43, -.465 + i * .046, .19);
      branch(root, knee, h * .016);
      for (const side of [-1, 1]) {
        const tip = joint(side === 1 ? .82 : .72, -.26 + i * .061, side * .35);
        branch(knee, tip, h * .009);
        fan(
          tip.x,
          tip.y,
          tip.z,
          r * (side === 1 ? .36 : .29),
          a + side * .35,
          171 + i * 16,
        );
      }
    }
  }

  const geometry = new BufferGeometry();
  geometry.setAttribute(
    "position",
    new BufferAttribute(new Float32Array(positions), 3),
  );
  geometry.setAttribute(
    "color",
    new BufferAttribute(new Uint8Array(colors), 3, true),
  );
  if (detail) {
    geometry.setAttribute(
      "flex",
      new BufferAttribute(new Float32Array(flex), 1),
    );
  }
  geometry.setIndex(faces);
  return geometry;
}
