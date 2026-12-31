import { expect } from "@std/expect";
import { Group } from "three/webgpu";
import { addGroveSprays } from "../src/scenes/grove-sprays";
import { loadModel, releaseModel } from "../src/scenes/graphics-load";

Deno.test("shoots use the same campus coordinates on each visit, independent of mesh scale", () => {
  function visit() {
    const root = new Group(), node = new Group();
    root.add(node);
    addGroveSprays(root);
    expect(root.children.length).toBe(1);
    node.scale.set(60, 5, 70);
    node.position.set(100, 7, 134);
    node.userData = { sprays: [20500, 500, 31500, 38, 0x51804c], tufts: [] };
    addGroveSprays(root);
    return root;
  }
  const a = visit(), b = visit();
  const get = (root) =>
    root.getObjectByName("grove_sprays").geometry.attributes;
  const positions = get(a).position;
  for (let i = 0; i < positions.count; i++) {
    const distance = Math.hypot(
      positions.getX(i) - 205,
      positions.getY(i) - 5,
      positions.getZ(i) - 315,
    );
    expect(distance).toBeLessThan(.85);
  }
  expect(get(a).position.array).toEqual(get(b).position.array);
  expect(get(a).color.array).toEqual(get(b).color.array);
  releaseModel(a);
  releaseModel(b);
});

for (
  const [file, shoots] of [["guiyang-yiqi", 11 * 18 * 4], [
    "xingtan-field",
    9 * 6 * 4 + 46 * 8,
  ]]
) {
  Deno.test(
    file + " decodes and releases a single batch of folded leaves",
    async () => {
      const bytes = await Deno.readFile(
        "public/campus-preview/" + file + ".glb",
      );
      const { scene } = await loadModel(
        bytes.buffer,
        new AbortController().signal,
        () => {},
      );
      const layout = scene.children.find((node) =>
        node.userData.sprays
      ).userData;
      expect(layout.sprays.length).toBe(shoots * 5);
      const batches = scene.children.filter((node) =>
        node.name === "grove_sprays"
      );
      expect(batches.length).toBe(1);
      const { geometry, material } = batches[0];
      expect(material.vertexColors).toBe(true);
      const field = file === "xingtan-field";
      const anchorFaces = shoots * (field ? 36 : 30) + layout.tufts.length * 4;
      const rimFaces = geometry.index.count / 3 - anchorFaces;
      if (field) expect(rimFaces).toBeGreaterThan(6000);
      else expect(rimFaces).toBe(0);
      expect(geometry.index.array).toBeInstanceOf(Uint16Array);
      expect(geometry.attributes.position.array.every(Number.isFinite)).toBe(
        true,
      );
      let disposed = 0;
      geometry.addEventListener("dispose", () => disposed++);
      releaseModel(scene);
      expect(disposed).toBe(1);
    },
  );
}
