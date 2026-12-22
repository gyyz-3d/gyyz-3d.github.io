import assert from "node:assert/strict";
import { readdir, readFile } from "node:fs/promises";
import { checkCampusAssets, checkCampusFiles } from "./campus-assets.mjs";

const files = await readdir("out", { recursive: true });
for (const file of ["BingSiteAuth.xml", "google56328bca11c0b6db.html"]) {
  assert.ok(files.includes(file), `Missing /${file} at the export root`);
  const source = await readFile(`public/${file}`);
  assert.ok(source.length > 0, `Empty public/${file}`);
  assert.ok(
    source.equals(await readFile(`out/${file}`)),
    `Exported /${file} differs from public/${file}`,
  );
  console.log(`Verified /${file} at the export root`);
}

checkCampusFiles(files);
await checkCampusAssets();
console.log("Verified exported campus assets");
await import("./seo-export.mjs");
