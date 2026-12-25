import { expect } from "@std/expect";
import sitemap from "../app/sitemap";
import { homeMetadata } from "../src/locale";
import { lastModified, pageMetadata } from "../src/site-metadata";

Deno.test("switching campus preserves the language and the canonical URL pair", () => {
  for (const old of [false, true]) {
    const zh = homeMetadata("zh", old);
    const en = homeMetadata("en", old);
    expect(zh.alternates.languages).toEqual(en.alternates.languages);
    expect(zh.alternates.languages["zh-Hans"]).toBe(zh.alternates.canonical);
    expect(zh.alternates.languages.en).toBe(en.alternates.canonical);
    expect(zh.openGraph.url).toBe(zh.alternates.canonical);
    expect(en.openGraph.url).toBe(en.alternates.canonical);
    expect(zh.other.dateUpdate).toBe(en.other.dateUpdate);
  }
});

Deno.test("sitemap dates follow page revisions and never default to build time", () => {
  for (const { url, lastModified: date } of sitemap()) {
    const path = new URL(url).pathname.replace(/^\/en\//, "/");
    expect(date).toBe(lastModified(path));
  }
  for (const path of ["/guides/xingtan-memory/", "/guides/cuishan/"]) {
    expect(lastModified(path)).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  }
  const unknown = "/guides/unknown/";
  expect(lastModified(unknown)).toBeUndefined();
  expect(
    pageMetadata("en", unknown, "Title", "Description", "cover").other
      .dateUpdate,
  ).toBeUndefined();
});
