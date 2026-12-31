import { expect } from "@std/expect";
import { Vector3 } from "three/webgpu";
import { readCrowns } from "../src/scenes/campus-crowns";
import { swayCanopy } from "../src/scenes/canopy-wind";
import { loadModel, releaseModel } from "../src/scenes/graphics-load";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldCampus } from "../src/scenes/old-campus";

async function load(url) {
  const bytes = await Deno.readFile("public" + url);
  return (await loadModel(bytes.buffer, new AbortController().signal, () => {}))
    .scene;
}

for (const campus of [guiyangCampus, oldCampus]) {
  const { id, landmarks } = campus("zh", (url) => url);
  Deno.test(
    id + " keeps each overview canopy attached to its source zone",
    async () => {
      const scene = await load("/campus-preview/" + id + "-yizhong.glb");
      scene.updateMatrixWorld(true);
      const base = scene.getObjectByName("base");
      const crowns = readCrowns(base);
      if (id === "guiyang") {
        expect(crowns.filter((c) => c.pine).length).toBe(470);
        expect(crowns.filter((c) => c.trunk).length).toBeGreaterThan(600);
      }
      const zone = scene.getObjectByName(
        "zone_" + (id === "guiyang" ? "plaza" : "river"),
      );
      const tips = zone.getObjectByName("canopy_tips");
      expect(tips.parent).toBe(zone);
      const center = new Vector3().fromBufferAttribute(
        tips.geometry.attributes.position,
        0,
      );
      expect(center.clone().applyMatrix4(tips.matrixWorld).distanceTo(center))
        .toBeLessThan(.001);
      expect(swayCanopy(scene, 200)).toBe(false);
      zone.visible = false;
      const visible = [];
      scene.traverseVisible((node) => visible.push(node));
      expect(visible.includes(tips)).toBe(false);
      releaseModel(scene);
    },
  );

  Deno.test(
    id +
      " uses one flexible foliage batch per detail, including both authored groves",
    async () => {
      const zones = new Map(landmarks.map(({ zone, url }) => [zone, url]));
      for (const [zone, url] of zones) {
        const scene = await load(url);
        const batches = [];
        scene.traverse((n) => {
          if (n.geometry?.attributes.flex) batches.push(n);
        });
        expect(batches.length).toBe(1);
        const [tips] = batches;
        const special = zone === "field" || zone === "yiqi";
        expect(tips.name).toBe(special ? "grove_sprays" : "canopy_tips");
        const { position, flex } = tips.geometry.attributes;
        expect(flex.count).toBe(position.count);
        expect(flex.array).toBeInstanceOf(Float32Array);
        expect(flex.array.some((v) => v > 0)).toBe(true);
        expect(flex.array.every((v) => v >= 0 && v <= 1)).toBe(true);
        expect(position.array.every(Number.isFinite)).toBe(true);
        const { array } = tips.geometry.index;
        expect(array).toBeInstanceOf(Uint16Array);
        expect(array.every((index) => index < position.count)).toBe(true);
        if (zone === "river") {
          expect(flex.array.some((v) => v === 0)).toBe(true);
        }
        expect(swayCanopy(scene, 1000)).toBe(true);
        expect(swayCanopy(scene, 3100)).toBe(false);
        expect(swayCanopy(scene)).toBe(false);
        let released = 0;
        tips.geometry.addEventListener("dispose", () => released++);
        releaseModel(scene);
        expect(released).toBe(1);
      }
    },
  );
}
