// Emit a versioned snapshot for the separately built game. No network required.
import { guiyangCampus } from "../src/scenes/guiyang-campus.ts";

const landmarks = ["entrance", "nanming", "library", "lake"].map((id) => ({
  id,
}));
for (const locale of ["zh", "en"]) {
  const campus = guiyangCampus(locale, String);
  for (const entry of landmarks) {
    const match = campus.landmarks.find((item) => item.id === entry.id);
    if (!match) throw new Error(`Missing ${locale} landmark: ${entry.id}`);
    entry[locale] = match.label;
  }
}
export const catalog = { version: 1, landmarks };
if (import.meta.main) console.log(JSON.stringify(catalog, null, 2));
