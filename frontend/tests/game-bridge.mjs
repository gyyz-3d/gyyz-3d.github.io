// Optional integration run with a sibling game build. Neither CI nor the site
// build needs the other repository, or the 90+ MiB game document.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { chromium } from "playwright";
import support from "../src/scenes/game-support.json" with { type: "json" };
import { serve } from "./static-server.mjs";

const [dist] = Deno.args;
if (!dist) throw new Error("Pass the path to the game dist directory");
assert.deepEqual(
  JSON.parse(await Deno.readTextFile(resolve(dist, "game-support.json"))),
  support,
);
const { server, base } = await serve("", resolve(dist, "index.html"));
const browser = await chromium.launch({ channel: "chromium" });
try {
  for (const mobile of [false, true]) {
    for (const lang of ["zh", "en"]) {
      const path = lang === "zh" ? "/tour/" : "/en/tour/";
      for (const id of support.landmarks) {
        const page = await browser.newPage({
          baseURL: base,
          viewport: mobile
            ? { width: 375, height: 812 }
            : { width: 1280, height: 800 },
          isMobile: mobile,
          hasTouch: mobile,
          reducedMotion: "reduce",
        });
        const activate = (node) => mobile ? node.tap() : node.click();
        const errors = [];
        page.on("pageerror", (e) => errors.push(e.message));
        await page.addInitScript(() =>
          localStorage.setItem("campus-statistics", "no")
        );
        const origin = path + "#landmark=" + id;
        await page.goto(origin);
        await page.locator("[data-detail-status=ready]").waitFor();
        await activate(page.locator(".viewer-game"));
        await page.waitForURL("/game/?lang=" + lang + "#landmark=" + id);
        await page.locator("html[data-ready=yes]").waitFor();
        await activate(page.locator("#where"));
        const links = page.locator(".tour-links a");
        assert.equal(await links.first().getAttribute("href"), origin);
        await activate(page.locator("#body .wide"));
        // Drive the same map action as a marker click, without pin pixel coordinates.
        const other = id === "lake" ? "entrance" : "lake";
        await page.evaluate((target) => {
          const point = campusTour.stops.find((s) => s.id === target);
          ui.action(20, point.marker.id);
        }, other);
        await page.waitForFunction((target) => {
          const { marker } = campusTour.stops.find((s) => s.id === target);
          const d = frame();
          return Math.hypot(d[128] - marker.x, d[129] - marker.y) < 1;
        }, other);
        await activate(page.locator("#where"));
        const destination = path + "#landmark=" + other;
        assert.deepEqual(
          await links.evaluateAll((nodes) =>
            nodes.map((a) => a.getAttribute("href"))
          ),
          [destination, origin, path],
        );
        const returnToStart = id === "library" || id === "nanming";
        await activate(links.nth(returnToStart ? 1 : 0));
        await page.waitForURL(returnToStart ? origin : destination);
        await page.locator(
          `[data-view="${
            returnToStart ? id : other
          }"][data-detail-status=ready]`,
        ).waitFor();
        assert.deepEqual(errors, []);
        console.log(mobile ? "touch" : "desktop", lang, id, "OK");
        await page.close();
      }
    }
  }
} finally {
  await browser.close();
  server.close();
}
