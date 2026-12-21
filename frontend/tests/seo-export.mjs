import assert from "node:assert/strict";
import { readFile, access } from "node:fs/promises";
import sharp from "sharp";
const origin = "https://gyyz-3d.github.io";
const slugs = [
  "nanming-lake",
  "campus-landmarks",
  "xingtan-memory",
  "spring-fruit",
];
const indexed = ["/", "/old/", ...slugs.map((s) => "/guides/" + s + "/")];
const map = await readFile("out/sitemap.xml", "utf8");
const urls = Array.from(map.matchAll(/<loc>(.*?)<\/loc>/g), (m) => m[1]);
assert.deepEqual(
  urls.sort(),
  indexed.flatMap((p) => [origin + p, origin + "/en" + p]).sort(),
);
assert.ok(
  (await readFile("out/robots.txt", "utf8")).includes(
    "Sitemap: " + origin + "/sitemap.xml",
  ),
);
const titles = new Set();
for (const lang of ["", "/en"]) {
  const links = new Set();
  for (const path of [
    ...indexed,
    "/tour/",
    "/old/tour/",
    "/unsupported/",
    "/old/unsupported/",
    "/privacy/",
  ]) {
    const file = "out" + lang + path + "index.html";
    const html = await readFile(file, "utf8");
    const url = origin + lang + path;
    const title = html.match(/<title>(.*?)<\/title>/)?.[1];
    assert.ok(title && !titles.has(title), file);
    titles.add(title);
    if (/unsupported|privacy/.test(path)) {
      assert.match(html, /<meta name="robots" content="noindex/);
      continue;
    }
    assert.ok(html.includes('rel="canonical" href="' + url + '"'), url);
    assert.ok(html.includes('property="og:url" content="' + url + '"'), url);
    for (const [locale, prefix] of [
      ["zh-Hans", ""],
      ["en", "/en"],
    ])
      assert.ok(
        html.includes(
          'hrefLang="' + locale + '" href="' + origin + prefix + path + '"',
        ),
        url,
      );
    const image = html.match(/property="og:image" content="([^"]+)"/)?.[1];
    assert.ok(image?.startsWith(origin + "/guide-images/"));
    const { width, height } = await sharp(
      "out" + new URL(image).pathname,
    ).metadata();
    assert.equal(width, 1200);
    assert.equal(height, 630);
    if (!indexed.includes(path)) continue;
    const schema = html.match(
      /<script type="application\/ld\+json">(.*?)<\/script>/,
    )?.[1];
    assert.equal(JSON.parse(schema).url, url);
    for (const [, href] of html.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
      const target = new URL(href, origin).pathname;
      await access("out" + target + (target.endsWith("/") ? "index.html" : ""));
      if (!path.includes("guides")) links.add(target);
    }
    if (path.includes("guides")) assert.match(html, /tour\/#landmark=/);
  }
  for (const slug of slugs)
    assert.ok(links.has(lang + "/guides/" + slug + "/"));
}
console.log(
  "Verified 22 static pages, sitemap, local links and preview images",
);
