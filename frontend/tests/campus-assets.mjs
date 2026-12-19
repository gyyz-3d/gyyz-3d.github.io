import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

// Intentionally independent of the scene manifest.
export const zones = ["courts", "hill", "plaza", "sport"];
const names = [
  "guiyang-yizhong.glb",
  "guiyang-yizhong.webp",
  ...zones.map((zone) => `guiyang-${zone}.glb`),
];

export function checkCampusFiles(exported) {
  assert.deepEqual(
    exported.filter((name) => /^campus-preview\//.test(name)).sort(),
    names.map((name) => `campus-preview/${name}`).sort(),
    "only the six approved Guiyang assets ship",
  );
}

export async function checkCampusAssets(base) {
  for (const name of names) {
    const path = `/campus-preview/${name}`;
    const poster = name.endsWith(".webp");
    let actual;
    if (base) {
      const response = await fetch(base + path);
      assert.equal(response.status, 200, path);
      assert.equal(
        response.headers.get("content-type"),
        poster ? "image/webp" : "model/gltf-binary",
        path,
      );
      actual = Buffer.from(await response.arrayBuffer());
    } else {
      actual = await readFile("out" + path);
    }
    assert.ok(actual.length > 1000, name);
    assert.ok(actual.equals(await readFile(`public/campus-preview/${name}`)), name);
    assert.equal(actual.subarray(0, 4).toString(), poster ? "RIFF" : "glTF");
    if (poster) assert.equal(actual.subarray(8, 12).toString(), "WEBP");
  }
}
