import { expect } from "@std/expect";
import {
  BufferGeometry,
  Color,
  LinearSRGBColorSpace,
  Uint8BufferAttribute,
} from "three/webgpu";
import { finishDetail } from "../src/scenes/campus-finish";
import { loadModel, releaseModel } from "../src/scenes/graphics-load";

Deno.test("baked visibility darkens masonry and separates glazed faces without flipping them", () => {
  const geometry = new BufferGeometry();
  const pane = new Color(0x39566a).getHex(LinearSRGBColorSpace);
  const rgb = [pane >> 16, pane >> 8 & 255, pane & 255, 225];
  geometry.setAttribute(
    "color",
    new Uint8BufferAttribute(
      [...rgb, ...rgb, ...rgb, 128, 96, 64, 145],
      4,
      true,
    ),
  );
  geometry.setIndex([0, 1, 2, 1, 3, 2]);
  expect(finishDetail(geometry)).toBe(true);
  expect([...geometry.index.array]).toEqual([1, 3, 2, 0, 1, 2]);
  expect(geometry.groups.map((g) => g.materialIndex)).toEqual([0, 1]);
  expect(geometry.attributes.color.array[12]).toBeLessThan(128);
  expect(geometry.attributes.color.array[15]).toBe(255);
});

Deno.test("unloading a glazed zone releases both shared materials exactly once", async () => {
  const bytes = await Deno.readFile("public/campus-preview/guiyang-courts.glb");
  const { scene } = await loadModel(
    bytes.buffer,
    new AbortController().signal,
    () => {},
  );
  const materials = new Set();
  scene.traverse((node) => {
    if (node.isMesh) {
      for (const mat of [node.material].flat()) materials.add(mat);
    }
  });
  expect(materials.size).toBe(3); // Opaque, glazed and flexible foliage.
  let disposed = 0;
  for (const mat of materials) {
    mat.addEventListener("dispose", () => disposed++);
  }
  releaseModel(scene);
  expect(disposed).toBe(materials.size);
});

Deno.test("glazing keeps indices above the 16-bit vertex range intact", () => {
  const geometry = new BufferGeometry();
  const pane = new Color(0x39566a).getHex(LinearSRGBColorSpace);
  const data = new Uint8Array(65539 * 4);
  for (const vertex of [65536, 65537, 65538]) {
    data.set([pane >> 16, pane >> 8 & 255, pane & 255, 255], 4 * vertex);
  }
  geometry.setAttribute("color", new Uint8BufferAttribute(data, 4, true));
  geometry.setIndex([65536, 65537, 65538, 3, 0, 2]);
  expect(finishDetail(geometry)).toBe(true);
  expect([...geometry.index.array]).toEqual([3, 0, 2, 65536, 65537, 65538]);
});

Deno.test("teaching detail has three south aprons and 24 raised stops, clear of the grass and north courts", async () => {
  const load = async (zone) =>
    (await loadModel(
      (await Deno.readFile("public/campus-preview/guiyang-" + zone + ".glb"))
        .buffer,
      new AbortController().signal,
      () => {},
    )).scene;
  const overview = await load("yizhong");
  expect(overview.getObjectByName("south_parking")).toBeUndefined();
  releaseModel(overview);
  const detail = await load("courts");
  const { geometry } = detail.getObjectByName("south_parking");
  const p = geometry.attributes.position;
  const counts = [0, 0, 0], c = Math.cos(.075), s = Math.sin(.075);
  let invalid = 0;
  for (let i = 0; i < p.count; i++) {
    const id = p.getX(i) < 300 ? 0 : p.getX(i) < 395 ? 1 : 2;
    const x = p.getX(i) - [226, 354, 452][id],
      z = p.getZ(i) - [489, 498, 506][id];
    const u = x * c + z * s, v = z * c - x * s;
    if (!(v > 8 && v < 27 && Math.abs(u) < 9.5)) invalid++;
    if (Math.abs(p.getY(i) - .278) < 1e-5) {
      if (
        Math.abs(u) > 7.25 ||
        Math.abs(v - ((id === 2 ? 20 : 19) * c - 4 * s - 1.835)) > .047
      ) invalid++;
      counts[id]++;
    }
  }
  expect(invalid).toBe(0);
  expect(counts).toEqual([32, 32, 32]);
  let disposed = 0;
  geometry.addEventListener("dispose", () => disposed++);
  releaseModel(detail);
  expect(disposed).toBe(1);
});
