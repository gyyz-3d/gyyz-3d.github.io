import { expect } from "@std/expect";
import { guides } from "../src/content/guides";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldCampus } from "../src/scenes/old-campus";
import { fragment, readView } from "../src/scenes/campus-address";
import { shareUrl } from "../src/site-urls";
Deno.test("both translations resolve all guide photos and stops to unique campus views", () => {
  expect(new Set(guides.map((g) => g.slug)).size).toBe(guides.length);
  for (const lang of ["zh", "en"]) {
    const campuses = [guiyangCampus, oldCampus].map((fn) => fn(lang, (x) => x));
    for (const g of guides) {
      expect(g[lang].intro.length).toBeGreaterThan(25);
      expect(g.photos[0]).toBe(g.stops[0]);
      expect(g.stops.filter((id) => g.photos.includes(id))).toEqual(g.photos);
      if (g.slug === "cuishan") {
        expect(g.old).toBe(false);
        expect(new Set(g.stops).size).toBe(8);
        expect(g.photos).toEqual(g.stops);
      } else {
        expect(g.photos).toHaveLength(2);
      }
      for (const id of g.photos) expect(g.stops).toContain(id);
      for (const id of g.stops) {
        const matches = campuses.filter(
          (c) => readView(fragment(id), c) === id,
        );
        expect(matches).toHaveLength(1);
        if (g.old !== null) expect(matches[0].id === "xingtan").toBe(g.old);
      }
    }
  }
});
Deno.test("share URLs retain camera and language without campaign parameters", () => {
  for (const hash of ["#landmark=lake", "#zone=life", ""]) {
    expect(shareUrl("https://example.org/en/tour/?source=private" + hash)).toBe(
      "https://example.org/en/tour/" + hash,
    );
  }
});
