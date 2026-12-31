import {
  BufferAttribute,
  BufferGeometry,
  Color,
  type Group,
  LinearSRGBColorSpace,
  Mesh,
  Vector3,
} from "three/webgpu";

// The model stores shoot tips and lawn roots in campus centimetres. Keep
// the new mesh beside the quantised nodes so their scale isn't applied twice.
export function addGroveSprays(root: Group) {
  const layout = root.children.find((node) => node.userData.sprays);
  if (!layout) return;
  const { sprays, tufts } = layout.userData;
  if (!Array.isArray(sprays) || !Array.isArray(tufts)) return;
  const field = layout.name === "detail_field";
  const rim = field && layout instanceof Mesh ? fieldRim(layout) : [];
  const mesh = new Mesh(groveGeometry(sprays, tufts, field, rim));
  mesh.name = "grove_sprays";
  root.add(mesh);
}

// Only the upper ring of each of the field's tall shade trees has these
// authored colours. Read before shading, retaining the autumn reds and golds.
function fieldRim(node: Mesh) {
  const palette = new Map([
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
    0x559154,
    0x7eac49,
    0x469059,
    0xb6bd47,
    0xa98433,
    0x367359,
  ].map((tone) => [new Color(tone).getHex(LinearSRGBColorSpace), tone]));
  const rim: number[] = [];
  const { color, position } = node.geometry.attributes;
  const swatch = new Color(), point = new Vector3();
  node.updateMatrix();
  for (let i = 0; i < position.count; i++) {
    point.fromBufferAttribute(position, i).applyMatrix4(node.matrix);
    if (point.y < 3.8) continue;
    const tone = palette.get(
      swatch.fromBufferAttribute(color, i).getHex(LinearSRGBColorSpace),
    );
    if (tone) rim.push(point.x, point.y, point.z, tone);
  }
  return rim;
}

function groveGeometry(
  sprays: number[],
  tufts: number[],
  field: boolean,
  rim: number[],
) {
  // The pavilion trees already have a solid core at each anchor. On the
  // field the entire terminal tuft grows from a twig, so fill its centre too.
  const fans = field ? 6 : 5;
  const leaves = fans * 3 * (sprays.length / 5) + 6 * (tufts.length / 3);
  const clusters = rim.length / 4;
  const vertices = leaves * 4 + clusters * 13;
  const indices = leaves * 6 + clusters * 36;
  const xyz = new Float32Array(vertices * 3);
  const rgb = new Uint8Array(vertices * 3);
  const flex = new Float32Array(vertices);
  const faces = vertices < 65536
    ? new Uint16Array(indices)
    : new Uint32Array(indices);
  const tone = new Color();
  let vertex = 0, index = 0;

  function point(x: number, y: number, z: number, gain: number, sun = 0) {
    const i = vertex++ * 3;
    xyz[i] = x;
    xyz[i + 1] = y;
    xyz[i + 2] = z;
    rgb[i] = Math.min(255, Math.round(255 * tone.r * gain + sun));
    rgb[i + 1] = Math.min(255, Math.round(255 * tone.g * gain + sun * 1.16));
    rgb[i + 2] = Math.min(255, Math.round(255 * tone.b * gain + sun * .24));
  }

  function fold(
    x: number,
    y: number,
    z: number,
    angle: number,
    length: number,
    rise: number,
    width: number,
    light: number,
    sun: number,
  ) {
    const c = Math.cos(angle), s = Math.sin(angle);
    const dx = c * length, dz = s * length;
    const mid = y + .5 * rise - width * .46;
    const a = vertex;
    flex[a + 1] = .26;
    flex[a + 2] = .6;
    flex[a + 3] = .28;
    point(x, y, z, light * .55);
    point(
      x + .46 * dx - s * width,
      mid,
      z + .46 * dz + c * width,
      light,
      sun * .29,
    );
    point(x + dx, y + rise, z + dz, light * 1.08, sun);
    point(
      x + .54 * dx + s * width,
      mid,
      z + .54 * dz - c * width,
      light * .83,
      sun * .17,
    );
    faces[index++] = a;
    faces[index++] = a + 1;
    faces[index++] = a + 2;
    faces[index++] = a;
    faces[index++] = a + 2;
    faces[index++] = a + 3;
  }

  for (let i = 0; i < sprays.length; i += 5) {
    const x = sprays[i] / 100, y = sprays[i + 1] / 100, z = sprays[i + 2] / 100;
    const r = sprays[i + 3] / 100;
    tone.setHex(sprays[i + 4]);
    // Overlap the broad inner folds. On the outside, offset two smaller
    // leaves from the same vein and let their ends curl down into the light.
    for (let j = 0; j < fans; j++) {
      const angle = x * 7.21 + z * 4.53 + j * 2.4;
      const c = Math.cos(angle), s = Math.sin(angle);
      const tier = j / (fans - 1);
      const wave = Math.cos(angle * 3);
      const length = r * ((field ? 1.07 : 1.47) + .14 * wave);
      const rise = r * (-.58 + tier * 1.13 + .13 * Math.sin(angle));
      const light = 1.13 + tier * .49;
      const sun = 36 + 19 * wave + tier * 14;
      const start = field ? 0 : .38;
      fold(
        x + c * length * start,
        y + rise * start,
        z + s * length * start,
        angle,
        length * (1 - start),
        rise * (1 - start),
        r * (field ? .73 : .36),
        light,
        sun,
      );
      for (let side = -1; side <= 1; side += 2) {
        const t = .53 + side * .07;
        fold(
          x + t * length * c,
          y + t * rise,
          z + t * length * s,
          angle + side * .78,
          length * .62,
          rise * .31 - r * (.49 + side * .13),
          r * (field ? .33 : .23),
          light * .91,
          sun * 1.19,
        );
      }
    }
  }

  for (let i = 0; i < rim.length; i += 4) {
    const x = rim[i], y = rim[i + 1], z = rim[i + 2];
    tone.setHex(rim[i + 3]);
    const angle = x * 9.34 + z * 5.21;
    // Six overlapping lobes meet at the ring vertex. Alternate drooping
    // tips with short notches to break up the silhouette from street level.
    const span = .57 + .17 * Math.cos(angle) + y * .026;
    const base = vertex;
    point(x, y, z, 1.24, 27);
    for (let j = 0; j < 12; j++) {
      const a = angle + j * Math.PI / 6;
      const notch = j % 2;
      flex[vertex] = notch ? .4 : .84;
      const wave = Math.sin(3 * angle + 2.4 * j);
      const length = span * ((notch ? .47 : 1.03) + .12 * wave);
      const drop = span * ((notch ? .37 : .64) + .24 * wave);
      point(
        x + Math.cos(a) * length,
        y - drop,
        z + Math.sin(a) * length,
        notch ? .93 : 1.17,
        notch ? 4 : 28 + 14 * wave,
      );
      faces[index++] = base;
      faces[index++] = base + 1 + (j + 1) % 12;
      faces[index++] = base + 1 + j;
    }
  }

  for (let i = 0; i < tufts.length; i += 3) {
    const x = tufts[i] / 100, y = tufts[i + 1] / 100, z = tufts[i + 2] / 100;
    const phase = x * 17.71 + z * 9.23;
    tone.setHex(Math.cos(phase) > 0 ? 0x779343 : 0x83994f);
    for (let j = 0; j < 6; j++) {
      const angle = phase + 2.4 * j;
      // A few warm fallen leaves lie at the edge of the tussocks.
      const dry = j === 5 && Math.sin(phase) > .12;
      if (dry) tone.setHex(0xbe813f);
      fold(
        x,
        y,
        z,
        angle,
        .031 + .017 * j,
        dry ? .038 : .14 - .013 * j + .023 * Math.sin(angle),
        dry ? .028 : .013,
        .96,
        dry ? 36 : 19,
      );
    }
  }

  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new BufferAttribute(xyz, 3));
  geometry.setAttribute("color", new BufferAttribute(rgb, 3, true));
  geometry.setAttribute("flex", new BufferAttribute(flex, 1));
  geometry.setIndex(new BufferAttribute(faces, 1));
  return geometry;
}
