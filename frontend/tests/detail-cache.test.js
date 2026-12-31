import { expect } from "@std/expect";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldCampus } from "../src/scenes/old-campus";
import { loadModel, releaseModel } from "../src/scenes/graphics-load";
import { DetailCache } from "../src/scenes/detail-cache";

Deno.test("the two most recently viewed groups survive, older GLBs can be decoded again", () => {
  const released = [];
  const cache = new DetailCache((group) => released.push(group));
  const courts = new ArrayBuffer(2);
  cache.remember("plaza", new ArrayBuffer(1), "plaza");
  cache.remember("courts", courts, "courts");
  expect(cache.model("plaza")).toBe("plaza");
  cache.remember("hill", new ArrayBuffer(4), "hill");
  expect(released).toEqual(["courts"]);
  expect(cache.model("courts")).toBeUndefined();
  expect(cache.bytes("courts")).toBe(courts);
  cache.remember("courts", courts, "courts-2");
  expect(released).toEqual(["courts", "plaza"]);
  cache.clear();
  expect(released).toEqual(["courts", "plaza", "hill", "courts-2"]);
  expect(cache.model("hill")).toBeUndefined();
  expect(cache.bytes("plaza")).toBeUndefined();
  expect(cache.bytes("courts")).toBeUndefined();
});

for (const campus of [guiyangCampus, oldCampus]) {
  const { id, landmarks } = campus("zh", (url) => url);
  Deno.test(`${id} retains fewer model bytes after the complete route, including cached GLBs`, async () => {
    const cache = new DetailCache(releaseModel);
    const sizes = new Map();
    for (const { zone, url } of landmarks) {
      if (cache.model(zone)) continue;
      const { scene, bytes } = await loadModel(
        cache.bytes(zone) ??
          Deno.readFile("public" + url).then((file) => new Response(file)),
        new AbortController().signal,
        () => {},
      );
      // Shared attributes must only count once, including interleaved buffers.
      const buffers = new Set();
      scene.traverse(({ geometry }) => {
        if (!geometry) return;
        for (
          const attr of [...Object.values(geometry.attributes), geometry.index]
        ) {
          if (attr) buffers.add(attr.array.buffer);
        }
      });
      sizes.set(
        zone,
        [...buffers].reduce((n, buffer) => n + buffer.byteLength, 0),
      );
      cache.remember(zone, bytes, scene);
    }
    let allDecoded = 0, retained = 0;
    for (const [zone, size] of sizes) {
      allDecoded += size;
      retained += cache.bytes(zone).byteLength;
      if (cache.model(zone)) retained += size;
    }
    cache.clear();
    console.log({ allDecoded, retained });
    expect(retained).toBeLessThan(allDecoded);
  });
}
