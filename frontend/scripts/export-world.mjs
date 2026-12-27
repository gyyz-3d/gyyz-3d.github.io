// Versioned offline snapshot. Anchors locate the tour pins, not safe spawns.
import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { guiyangCampus } from "../src/scenes/guiyang-campus.ts";
import { buildSearchIndex } from "../src/scenes/campus-search.ts";

const campus = guiyangCampus("zh", String);
const english = guiyangCampus("en", String).landmarks;
const search = buildSearchIndex(campus.landmarks, english);

export const world = {
  version: 1,
  landmarks: campus.landmarks.map((stop, index) => {
    const other = english[index];
    const { id, area, zone, anchor } = stop;
    if (id !== other.id || zone !== other.zone) {
      throw new Error(`Translated landmark mismatch: ${id}`);
    }
    const { names, aliases } = search[index];
    return {
      id,
      zh: stop.label,
      en: other.label,
      description: { zh: stop.description, en: other.description },
      area,
      zone,
      anchor,
      aliases: [...new Set([...names, ...aliases])],
    };
  }),
};

export async function models() {
  const paths = new Set([campus.model, ...campus.landmarks.map((v) => v.url)]);
  const models = [];
  for (const path of paths) {
    const data = await readFile(new URL("../public" + path, import.meta.url));
    models.push({
      path,
      bytes: data.length,
      sha256: createHash("sha256").update(data).digest("hex"),
    });
  }
  return { version: 1, models };
}

if (import.meta.main) {
  const manifest = Deno.args.includes("--models") ? await models() : world;
  console.log(JSON.stringify(manifest, null, 2));
}
