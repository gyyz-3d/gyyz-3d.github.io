import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

// Intentionally independent of the scene manifest.
export const zones = [
  "bi-garden",
  "boya",
  "centenary",
  "courts",
  "east-sport",
  "garden",
  "hill",
  "history",
  "intl",
  "north",
  "plaza",
  "residences",
  "services",
  "sport",
  "spring-fruit",
  "yiqi",
  "zhuguang",
];
export const oldZones = ["class", "field", "hall", "river"];
const names = [
  "xingtan-yizhong.glb",
  "xingtan-yizhong.webp",
  ...oldZones.map((zone) => `xingtan-${zone}.glb`),
  "guiyang-yizhong.glb",
  "guiyang-yizhong.webp",
  ...zones.map((zone) => `guiyang-${zone}.glb`),
];

export function checkCampusFiles(exported) {
  assert.deepEqual(
    exported.filter((name) => /^campus-preview\//.test(name)).sort(),
    names.map((name) => `campus-preview/${name}`).sort(),
    "only the approved campus assets ship",
  );
}

export async function checkCampusAssets() {
  for (const name of names) {
    const path = `/campus-preview/${name}`;
    const poster = name.endsWith(".webp");
    const actual = await readFile("out" + path);
    assert.ok(actual.length > 1000, name);
    assert.ok(
      actual.equals(await readFile(`public/campus-preview/${name}`)),
      name,
    );
    assert.equal(actual.subarray(0, 4).toString(), poster ? "RIFF" : "glTF");
    if (poster) assert.equal(actual.subarray(8, 12).toString(), "WEBP");
  }
}
