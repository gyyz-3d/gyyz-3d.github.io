import assert from "node:assert/strict";
import { access, readFile } from "node:fs/promises";
import sharp from "sharp";
import { guides } from "../src/content/guides";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldCampus } from "../src/scenes/old-campus";
import { lastModified } from "../src/site-metadata";

const origin = "https://gyyz-3d.github.io";
// Keep a published route from disappearing together with its source entry.
const slugs = [
  "cuishan",
  "nanming-lake",
  "campus-landmarks",
  "xingtan-memory",
  "spring-fruit",
];
assert.deepEqual(guides.map((g) => g.slug).sort(), [...slugs].sort());
const homes = ["/", "/old/"];
const directories = homes.map((home) => home + "guides/");
const indexed = [
  ...homes,
  ...directories,
  ...slugs.map((s) => "/guides/" + s + "/"),
];
const map = await readFile("out/sitemap.xml", "utf8");
const entries = [...map.matchAll(/<url>([\s\S]*?)<\/url>/g)];
const urls = entries.map(([, entry]) => {
  const locations = [...entry.matchAll(/<loc>(.*?)<\/loc>/g)];
  assert.equal(locations.length, 1, entry);
  const url = locations[0][1];
  const path = new URL(url).pathname.replace(/^\/en\//, "/");
  const date = lastModified(path);
  const dates = Array.from(
    entry.matchAll(/<lastmod>(.*?)<\/lastmod>/g),
    (m) => m[1],
  );
  assert.deepEqual(dates, date ? [date] : [], url);
  return url;
});
assert.deepEqual(
  urls.sort(),
  indexed.flatMap((p) => [origin + p, origin + "/en" + p]).sort(),
);
const robots = await readFile("out/robots.txt", "utf8");
assert.ok(robots.includes("Sitemap: " + origin + "/sitemap.xml"));
const directives = robots.toLowerCase().split(/\r?\n/).map((line) =>
  line.trim()
).filter(Boolean);
const blocked = [
  "claudebot",
  "claude-web",
  "claude-user",
  "claude-searchbot",
  "anthropic-ai",
];
assert.deepEqual(directives, [
  ...blocked.map((agent) => "user-agent: " + agent),
  "disallow: /",
  "user-agent: *",
  "allow: /",
  "sitemap: " + origin + "/sitemap.xml",
]);

function checkLandmarks(html, lang, path, campuses) {
  const actual = Array.from(
    html.matchAll(/<a\b[^>]*\bhref="([^"]*#landmark=[^"]*)"/g),
    (match) => match[1],
  );
  const campus = campuses.find((c) => path === c.home + "guides/");
  const expected = [];
  if (campus) {
    for (const area of campus.areas) {
      for (const landmark of campus.landmarks) {
        if (landmark.area === area.id) {
          expected.push(campus.home + "tour/#landmark=" + landmark.id);
        }
      }
    }
    assert.equal(expected.length, campus.landmarks.length, path);
  } else {
    const guide = guides.find((g) => path === "/guides/" + g.slug + "/");
    for (const id of guide.stops) {
      const matches = campuses.filter((c) =>
        c.landmarks.some((l) => l.id === id)
      );
      assert.equal(matches.length, 1, path + " " + id);
      expected.push(matches[0].home + "tour/#landmark=" + id);
    }
  }
  assert.equal(actual.length, expected.length, lang + path);
  expected.forEach((href, index) => {
    assert.equal(
      actual[index],
      lang + href,
      `${lang}${path} link ${index + 1}: expected ${lang}${href}, got ${
        actual[index]
      }`,
    );
  });
  return actual.length;
}

let site;
function checkSchema(source, html, lang, path, language) {
  const url = origin + lang + path;
  const schemas = [
    ...source.matchAll(
      /<script type="application\/ld\+json">([\s\S]*?)<\/script>/g,
    ),
  ];
  assert.equal(schemas.length, 1, url);
  const data = JSON.parse(schemas[0][1]);
  assert.equal(data["@context"], "https://schema.org", url);
  assert.equal(data["@id"], url);
  assert.equal(data.url, url);
  assert.equal(data.inLanguage, language, url);
  assert.ok(data.name?.trim() && data.description?.trim(), url);
  site ??= data.isPartOf;
  assert.ok(site, url);
  assert.equal(site["@type"], "WebSite", url);
  assert.equal(site["@id"], origin + "/#website", url);
  assert.equal(site.url, origin + "/", url);
  assert.ok(site.name?.trim(), url);
  assert.deepEqual(site.inLanguage, ["zh-Hans", "en"], url);
  assert.deepEqual(data.isPartOf, site, url);
  const directory = directories.includes(path);
  const tour = path.endsWith("/tour/");
  assert.equal(
    data["@type"],
    tour ? "WebApplication" : directory ? "CollectionPage" : "WebPage",
    url,
  );
  const parts = homes.includes(path)
    ? [url + "guides/", url + "tour/"]
    : directory
    ? guides.filter((g) => g.old === null || g.old === path.startsWith("/old/"))
      .map((g) => origin + lang + "/guides/" + g.slug + "/")
    : [];
  assert.deepEqual(
    data.hasPart ?? [],
    parts.map((part) => ({ "@id": part })),
    url,
  );
  for (const part of parts) {
    assert.ok(
      html.includes('href="' + new URL(part).pathname + '"'),
      url + " " + part,
    );
  }
}

let landmarkCount = 0;
const titles = new Set();
for (const lang of ["", "/en"]) {
  const locale = lang ? "en" : "zh";
  const language = lang ? "en" : "zh-Hans";
  const campuses = [guiyangCampus, oldCampus].map((build, i) => ({
    ...build(locale, String),
    home: homes[i],
  }));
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
    const source = await readFile(file, "utf8");
    // Do not count hydration data or scripts as rendered links or text.
    const html = source.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "");
    assert.ok(html.includes('<html lang="' + language + '"'), file);
    const url = origin + lang + path;
    const title = html.match(/<title>(.*?)<\/title>/)?.[1];
    assert.ok(title && !titles.has(title), file);
    titles.add(title);
    if (/unsupported|privacy/.test(path)) {
      assert.match(html, /<meta name="robots" content="noindex/);
      continue;
    }
    for (
      const [tag] of html.matchAll(
        /<meta\b[^>]*\bname="(?:robots|googlebot|bingbot|baiduspider)"[^>]*>/gi,
      )
    ) {
      assert.doesNotMatch(
        tag,
        /\b(?:noindex|nosnippet|none|nofollow|max-snippet:\s*0)\b/i,
        file,
      );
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
    const dates = Array.from(
      html.matchAll(/<meta name="dateUpdate" content="([^"]+)"/g),
      (m) => m[1],
    );
    const date = lastModified(path);
    assert.deepEqual(dates, date ? [date] : [], file);
    if (date) {
      assert.match(date, /^\d{4}-\d{2}-\d{2}$/, file);
      assert.equal(new Date(date).toISOString().slice(0, 10), date, file);
    }
    checkSchema(source, html, lang, path, language);
    if (path.endsWith("/tour/")) continue;
    assert.match(html, /<h1\b[^>]*>[^<]+<\/h1>/, file);
    for (const [, href] of html.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
      const target = new URL(href, origin).pathname;
      // The game has its own Pages deployment. Check its exact public URL here.
      if (target === "/game/") {
        assert.equal(path, "/");
        assert.equal(href, "/game/?lang=" + (lang ? "en" : "zh"));
        continue;
      }
      await access("out" + target + (target.endsWith("/") ? "index.html" : ""));
    }
    if (homes.includes(path)) {
      assert.ok(html.includes('href="' + lang + path + 'guides/"'), file);
      assert.ok(html.includes('href="' + lang + '/privacy/"'), file);
      assert.doesNotMatch(
        html,
        /tour\/#landmark=|class="stories"|class="privacy-switch"/,
      );
    } else {
      assert.match(html, /<h2\b[^>]*>[^<]+<\/h2>/, file);
      if (!directories.includes(path)) {
        assert.match(html, /<p class="deck">[^<]+<\/p>/, file);
      }
      landmarkCount += checkLandmarks(html, lang, path, campuses);
    }
  }
}
console.log(
  `Verified ${titles.size} static pages, ${urls.length} sitemap URLs, ${landmarkCount} landmark links, metadata and preview images`,
);
