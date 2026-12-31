import { Color, LinearSRGBColorSpace, type Mesh, Vector3 } from "three/webgpu";

const swatches = (...colors: number[]) =>
  new Set(colors.map((hex) => new Color(hex).getHex(LinearSRGBColorSpace)));
const conifers = swatches(0x246659, 0x348366);
const earlyCherry = swatches(0xfff2ec, 0xffebe7, 0xfee0df, 0xffe9e1, 0xfff5ed);
const blossoms = swatches(0xddaa92, 0xe7bbad, 0xe7b9a6, 0xfff0da);
const standard = swatches(
  0x629d45,
  0x80b548,
  0x429575,
  0x34805a,
  0x9cc147,
  0x39795b,
  0x247c68,
  0xe78a36,
  0xf2b336,
  0xd75732,
);

// Mesh.crown has a level rim tilted away from the apex. Collect the top
// fan by shared index, independent of Meshopt's vertex and triangle order.
export function readCrowns(mesh: Mesh) {
  const { position, color } = mesh.geometry.attributes;
  const faces = mesh.geometry.index?.array;
  if (!color || !faces) return [];
  const fans = new Map<number, number[]>();
  function edge(a: number, b: number, top: number) {
    if (
      color.getY(top) <= color.getY(a) || color.getY(a) !== color.getY(b) ||
      color.getX(a) !== color.getX(b) || color.getZ(a) !== color.getZ(b)
    ) return;
    const fan = fans.get(top);
    if (fan) fan.push(a);
    else fans.set(top, [a]);
  }
  for (let i = 0; i < faces.length; i += 3) {
    const a = faces[i], b = faces[i + 1], c = faces[i + 2];
    const u = position.getY(a), v = position.getY(b), w = position.getY(c);
    if (u === v && w > u) edge(a, b, c);
    else if (v === w && u > v) edge(b, c, a);
    else if (w === u && v > w) edge(c, a, b);
  }
  const result = [];
  const point = (i: number) =>
    new Vector3().fromBufferAttribute(position, i)
      .applyMatrix4(mesh.matrixWorld);
  for (const [i, fan] of fans) {
    if (fan.length < 3 || fan.length > 10) continue;
    const top = point(i);
    const rim = fan.map(point);
    const center = new Vector3();
    for (const p of rim) center.add(p);
    center.divideScalar(fan.length);
    const r = center.distanceTo(rim[0]);
    const rise = top.y - center.y;
    if (
      r < .2 || rise < .08 ||
      rim.some((p) => Math.abs(center.distanceTo(p) - r) > .03)
    ) continue;
    const tone = new Color().fromBufferAttribute(color, fan[0]);
    const key = tone.getHex(LinearSRGBColorSpace);
    // Stonework, statuary and lamps also use Mesh.crown. Keep only
    // foliage hues, including the sunlit near-white cherry blossoms.
    const { r: red, g, b } = tone;
    const green = g > red * 1.04 && g > b;
    const autumn = red > g * 1.14 &&
      (g > b * 2.9 && red > .23 || b > g * .8 || red > g * 5);
    const cherry = earlyCherry.has(key) && fan.length === 5;
    if (!green && !autumn && !cherry && !blossoms.has(key)) continue;
    const pine = conifers.has(key) && fan.length === 5;
    const upright = pine || cherry;
    if (
      Math.abs(center.x - top.x - (upright ? 0 : .27 * r)) > .025 ||
      Math.abs(center.z - top.z + (upright ? 0 : .1 * r)) > .025
    ) continue;
    const h = pine ? rise : cherry ? 1.59 * r : rise / .355;
    center.set(top.x + (upright ? 0 : .16 * r), top.y - h * .5, top.z);
    const trunk = standard.has(key) && (fan.length === 7 || fan.length === 4) &&
      h > 2.4 && r / h >= .39 && r / h <= .57;
    const kind = pine || green && h > 3.15 * r
      ? "needle"
      : green
      ? "broad"
      : red > .58 && b > .27
      ? "flower"
      : g > b * 2.9 && red < 5 * g
      ? "gold"
      : "maple";
    result.push({ center, rim, r, h, tone, trunk, pine, kind });
  }
  return result;
}

export type Crown = ReturnType<typeof readCrowns>[number];
