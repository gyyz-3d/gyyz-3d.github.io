import { readdir } from "node:fs/promises";
import { checkCampusAssets, checkCampusFiles } from "./campus-assets.mjs";

checkCampusFiles(await readdir("out", { recursive: true }));
await checkCampusAssets();
console.log("Verified exported campus assets");
await import("./seo-export.mjs");
