import { type BufferGeometry, Color, LinearSRGBColorSpace } from "three/webgpu";

// Glazing stops in the campus exports, including the sky and sill ends of
// gradients. All three vertices must match. Avoid blue roofs and sign boards.
const glass = new Set([
  0x16344d,
  0x203d50,
  0x6095a8,
  0x225269,
  0x305b6c,
  0x84c1d4,
  0xa2d7dd,
  0x34556a,
  0x39566a,
  0x568595,
  0x497787,
  0x436c7a,
  0x316a72,
  0x204251,
  0x152e39,
  0x32758a,
  0x3c8889,
  0x507786,
  0x445b6d,
  0x295363,
  0x5a9fac,
  0x344955,
  0x547078,
  0x466175,
  0x256074,
  0x31919c,
  0x305e71,
  0x278b91,
  0x4a9099,
  0x478da3,
  0x203744,
  0x293f4b,
  0x587887,
  0x628694,
  0x3e607b,
  0x8dbbd1,
  0x426170,
  0x304c59,
  0x163544,
  0x203844,
  0x52808f,
  0x45829c,
  0x183946,
  0x293740,
  0x49727b,
  0x497489,
  0x1a4956,
  0x1c4148,
  0x5396a1,
  0x518197,
  0x233e4a,
  0x304e56,
  0x739aa8,
  0x80a8b0,
  0x2b4852,
  0x235f69,
  0x25818a,
  0x61a2a8,
  0x253943,
  0x7896a0,
  0x6c8d9d,
  0x54707a,
  0x204550,
  0x27525b,
  0x70a1a6,
  0x719ca1,
  0x448994,
  0x59b7bc,
  0x375565,
  0x1f4450,
  0x214857,
  0x77b6bf,
  0x68aaba,
  0x325b6d,
  0x3d7580,
  0x82c4c6,
  0x6eb2b8,
  0x223d51,
  0x27465d,
  0x628ba4,
  0x192f40,
  0x264451,
  0x516f7d,
  0x628896,
  0x193649,
  0x25485a,
  0x638597,
  0x7497a6,
  0x27485b,
  0x34586b,
  0x84b8c8,
  0x91c8d3,
  0x1b3849,
  0x234456,
  0x6596a2,
  0x72a6b7,
  0x384448,
  0x313a42,
  0x5c6c76,
  0x4e6874,
].map((tone) => new Color(tone).getHex(LinearSRGBColorSpace)));

// Opaque detail meshes carry sky visibility in the fourth colour byte.
// Resolve it once at decode time. Smaller swatches keep their authored
// hue, and the overview and older RGB-only exports pass through unchanged.
export function finishDetail(geometry: BufferGeometry) {
  const { color } = geometry.attributes;
  const indices = geometry.index?.array;
  if (
    color?.itemSize !== 4 || !(color.array instanceof Uint8Array) ||
    !color.normalized || !indices || "data" in color
  ) return false;
  const data = color.array;
  const pane = new Uint8Array(color.count);
  for (let i = 0; i < data.length; i += 4) {
    const rgb = data[i] << 16 | data[i + 1] << 8 | data[i + 2];
    const glazed = glass.has(rgb);
    pane[i / 4] = +glazed;
    const shade = (255 - data[i + 3]) / 255;
    const gain = 1 - shade * (glazed ? .38 : .83);
    for (let c = 0; c < 3; c++) data[i + c] = Math.round(data[i + c] * gain);
    data[i + 3] = 255;
  }
  // Partition once without creating another GPU buffer. Keep adjacent
  // triangles together within each group for landmark visibility tests.
  const order = indices instanceof Uint32Array
    ? new Uint32Array(indices.length)
    : new Uint16Array(indices.length);
  let solid = 0, window = order.length;
  for (let i = 0; i < indices.length; i += 3) {
    const a = indices[i], b = indices[i + 1], c = indices[i + 2];
    const glazed = pane[a] && pane[b] && pane[c];
    if (glazed) window -= 3;
    const j = glazed ? window : solid;
    order[j] = a;
    order[j + 1] = b;
    order[j + 2] = c;
    if (!glazed) solid += 3;
  }
  if (solid === order.length) return false;
  indices.set(order);
  if (solid) geometry.addGroup(0, solid, 0);
  geometry.addGroup(solid, order.length - solid, 1);
  return true;
}
