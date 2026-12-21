import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { checkCampusAssets, checkCampusFiles } from "./campus-assets.mjs";

const files = await readdir("out", { recursive: true });
const bing = "BingSiteAuth.xml";
assert.ok(files.includes(bing), `Missing /${bing} at the export root`);
const source = await readFile(`public/${bing}`);
assert.ok(source.length > 0, `Empty public/${bing}`);
assert.ok(
  source.equals(await readFile(`out/${bing}`)),
  `Exported /${bing} differs from public/${bing}`,
);
console.log(`Verified /${bing} at the export root`);

checkCampusFiles(files);
await checkCampusAssets();
console.log("Verified exported campus assets");
await import("./seo-export.mjs");
