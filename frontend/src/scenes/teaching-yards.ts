import {
  BufferAttribute,
  BufferGeometry,
  Color,
  type Group,
  Mesh,
} from "three/webgpu";

// Only the full teaching zone has a clear apron. The north badminton
// courts, the kerbs at u = ±8.66 and the grass islands belong to the GLB.
const ink = 0x213745, cream = 0xfff0c8, gold = 0xffb536;
const c = Math.cos(.075), s = Math.sin(.075);
export function addTeachingYards(root: Group) {
  if (!root.getObjectByName("detail_courts")) return;
  const vertices: number[] = [], indices: number[] = [], colors: number[] = [];
  const paint = new Color();
  for (
    const [x, z, depth, accent] of [
      [226, 489, 19, 0xde5a40],
      [354, 498, 19, 0x258384],
      [452, 506, 20, 0xe3a33d],
    ]
  ) {
    // One indexed batch, with separate faces only at changes of pigment.
    const block = (
      u: number,
      y: number,
      v: number,
      width: number,
      height: number,
      length: number,
      tone: number,
      bevel = 0,
    ) => {
      const start = vertices.length / 3;
      const { r, g, b } = paint.setHex(tone);
      for (let level = height ? 0 : 1; level <= 1; level++) {
        for (const [i, j] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) {
          const a = u + i * width / 2, d = v + j * (length / 2 - level * bevel);
          vertices.push(
            x + a * c - d * s,
            y + level * height,
            z + d * c + a * s,
          );
          const light = level ? 255 : 151;
          colors.push(
            Math.round(r * light),
            Math.round(g * light),
            Math.round(b * light),
          );
        }
      }
      if (height) {
        for (let i = 0; i < 4; i++) {
          const a = start + i, b = start + (i + 1) % 4;
          indices.push(a, b, b + 4, a, b + 4, a + 4);
        }
      }
      const k = start + (height ? 4 : 0);
      indices.push(k, k + 1, k + 2, k, k + 2, k + 3);
    };
    const tile = (
      u: number,
      v: number,
      y: number,
      w: number,
      d: number,
      tint: number,
    ) => block(u, y, v, w, 0, d, tint);
    const offset = 4 * c + depth * s, row = depth * c - 4 * s;
    tile(0, 17.5, .108, 13.5, 17.96, 0xb8b4a9);
    for (let j = 0; j < 9; j++) {
      tile(0, 9.5 + 2 * j, .112, 13.38, 1.963, j % 2 ? 0xdfd5c0 : 0xdcd2c2);
    }
    for (const u of [-offset, -2.05, 2.05, offset]) {
      tile(u, row, .117, 3.11, 5.83, 0x5a707b);
      for (let j = 0; j < 5; j++) {
        tile(
          u,
          row - 2.23 + j * 1.115,
          .12,
          2.95,
          1.09,
          j % 2 ? 0x748791 : 0x71848e,
        );
      }
      tile(u, row - 2.84, .126, 3, .097, cream);
      tile(u, row - 2.63, .126, 1.98, .08, gold);
      for (const side of [-1, 1]) {
        tile(u + side * 1.49, row, .129, .115, 5.8, cream);
        tile(u + side * 1.22, row + 2.84, .132, .54, .1, cream);
        const tyre = u + side * .85, stop = row - 1.835;
        tile(tyre, row, .124, .39, 5.13, 0x647a84);
        tile(tyre, stop, .128, .78, .28, 0x4a5862);
        block(tyre, .13, stop, .65, .148, .18, ink, .044);
        for (const band of [-.172, .172]) {
          block(tyre + band, .136, stop, .129, .149, .186, gold, .044);
        }
      }
    }
    for (const side of [-1, 1]) {
      const post = side * 9.07;
      block(post, .42, 14.26, .119, 1.13, .12, ink);
      block(post, 1.51, 14.26, .7, .76, .1, 0x1c6073);
      block(post, 2.27, 14.26, .74, .068, .15, accent);
      for (
        const [dx, y, w, h] of [[-.12, 1.62, .09, .49], [.01, 2.02, .25, .09], [
          .01,
          1.84,
          .25,
          .09,
        ], [.13, 1.86, .092, .24]]
      ) {
        for (const face of [-1, 1]) {
          block(post + dx * face, y, 14.26 + .06 * face, w, h, .022, cream);
        }
      }
    }
    // A timber bench and club notice board on the inside of the west kerb.
    for (const side of [-1, 1]) {
      block(-8.98, .39, 15.98 + side * .84, .42, .17, .122, ink);
      block(-8.98, .39, 12.68 + side * .82, .094, 1.65, .09, ink);
    }
    for (let i = -1; i <= 1; i++) {
      block(-8.98 + i * .159, .56, 15.98, .14, .085, 2.12, 0xba7346);
    }
    block(-8.98, .96, 12.68, .14, 1.12, 1.93, 0x176459);
    block(-8.98, 2.08, 12.68, .32, .075, 2.05, accent);
    // The reverse faces the planted island, with a slatted timber back.
    for (let i = -5; i <= 5; i++) {
      block(
        -9.07,
        1.02,
        12.68 + i * .171,
        .05,
        1,
        .159,
        i % 2 ? 0xa26049 : 0xb3794e,
      );
    }
    for (let i = -1; i <= 1; i++) {
      block(-8.90, 1.17 + .087 * i, 12.68 + i * .56, .04, .58, .445, cream);
      block(
        -8.87,
        1.51 + .087 * i,
        12.68 + i * .56,
        .015,
        .16,
        .34,
        i ? accent : gold,
      );
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute(
    "position",
    new BufferAttribute(new Float32Array(vertices), 3),
  );
  geometry.setAttribute(
    "color",
    new BufferAttribute(new Uint8Array(colors), 3, true),
  );
  geometry.setIndex(indices);
  const mesh = new Mesh(geometry);
  mesh.name = "south_parking";
  root.add(mesh);
}
