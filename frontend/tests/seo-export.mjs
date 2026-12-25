import assert from "node:assert/strict";
import { access, readFile } from "node:fs/promises";
import sharp from "sharp";
const origin = "https://gyyz-3d.github.io";
const slugs = [
  "cuishan",
  "nanming-lake",
  "campus-landmarks",
  "xingtan-memory",
  "spring-fruit",
];
const homes = ["/", "/old/"];
const directories = homes.map((home) => home + "guides/");
const indexed = [
  ...homes,
  ...directories,
  ...slugs.map((s) => "/guides/" + s + "/"),
];
const map = await readFile("out/sitemap.xml", "utf8");
const urls = Array.from(map.matchAll(/<loc>(.*?)<\/loc>/g), (m) => m[1]);
assert.deepEqual(
  urls.sort(),
  indexed.flatMap((p) => [origin + p, origin + "/en" + p]).sort(),
);
const robots = await readFile("out/robots.txt", "utf8");
assert.ok(robots.includes("Sitemap: " + origin + "/sitemap.xml"));
const groups = robots
  .split(/\n\n+/)
  .map((group) => group.toLowerCase().split("\n"));
for (
  const agent of [
    "claudebot",
    "claude-web",
    "claude-user",
    "claude-searchbot",
    "anthropic-ai",
    "*",
  ]
) {
  const group = groups.find((lines) => lines.includes("user-agent: " + agent));
  assert.ok(group?.includes(agent === "*" ? "allow: /" : "disallow: /"), agent);
}
const titles = new Set();
for (const lang of ["", "/en"]) {
  const links = new Set();
  for (
    const path of [
      ...indexed,
      "/tour/",
      "/old/tour/",
      "/unsupported/",
      "/old/unsupported/",
      "/privacy/",
    ]
  ) {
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
    const description = html.match(
      /<meta name="description" content="([^"]+)"/,
    )?.[1];
    assert.ok([...title].length <= 32, file);
    assert.ok(description && [...description].length <= 200, file);
    assert.ok(html.includes('rel="canonical" href="' + url + '"'), url);
    assert.ok(html.includes('property="og:url" content="' + url + '"'), url);
    for (
      const [locale, prefix] of [
        ["zh-Hans", ""],
        ["en", "/en"],
      ]
    ) {
      assert.ok(
        html.includes(
          'hrefLang="' + locale + '" href="' + origin + prefix + path + '"',
        ),
        url,
      );
    }
    const image = html.match(/property="og:image" content="([^"]+)"/)?.[1];
    assert.ok(image?.startsWith(origin + "/guide-images/"));
    const { width, height } = await sharp(
      "out" + new URL(image).pathname,
    ).metadata();
    assert.equal(width, 1200);
    assert.equal(height, 630);
    const dates = [
      ...html.matchAll(/<meta name="dateUpdate" content="([^"]+)"/g),
    ];
    assert.equal(dates.length, 1, file);
    const date = dates[0][1];
    assert.match(date, /^\d{4}-\d{2}-\d{2}$/, file);
    assert.equal(new Date(date).toISOString().slice(0, 10), date, file);
    const schema = html.match(
      /<script type="application\/ld\+json">(.*?)<\/script>/,
    )?.[1];
    const data = JSON.parse(schema);
    assert.equal(data.url, url, file);
    assert.ok(data.name?.trim(), file);
    if (path.endsWith("/tour/")) {
      assert.equal(data["@type"], "WebApplication", file);
      assert.equal(data.inLanguage, lang ? "en" : "zh-Hans", file);
      continue;
    }
    for (const [, href] of html.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
      const target = new URL(href, origin).pathname;
      await access("out" + target + (target.endsWith("/") ? "index.html" : ""));
      if (directories.includes(path)) links.add(target);
    }
    if (homes.includes(path)) {
      assert.ok(html.includes('href="' + lang + path + 'guides/"'), file);
      assert.ok(html.includes('href="' + lang + '/privacy/"'), file);
      assert.doesNotMatch(
        html,
        /tour\/#landmark=|class="stories"|class="privacy-switch"/,
      );
    } else {
      assert.match(html, /tour\/#landmark=/);
      if (directories.includes(path)) {
        assert.equal(data["@type"], "CollectionPage");
        assert.equal(
          [...html.matchAll(/href="[^"]*tour\/#landmark=/g)].length,
          path === "/old/guides/" ? 17 : 65,
        );
      }
    }
  }
  for (const slug of slugs) {
    assert.ok(links.has(lang + "/guides/" + slug + "/"));
  }
}
console.log(
  "Verified 28 static pages, sitemap, local links and preview images",
);
