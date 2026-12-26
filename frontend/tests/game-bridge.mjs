// Optional integration run with a sibling game build. Neither CI nor the site
// build needs the other repository, or the 90+ MiB game document.
import { pathToFileURL } from "node:url";
import { catalog } from "../scripts/export-tour.mjs";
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
assert.deepEqual(
  JSON.parse(
    await Deno.readTextFile(resolve(dist, "../src/game/tour-v1.json")),
  ),
  catalog,
);
const { server, base } = await serve("", resolve(dist, "index.html"));
let downloads = 0;
server.on("request", (req) => {
  if (req.url.split("?")[0] === "/game/") downloads++;
});
const browser = await chromium.launch({ channel: "chromium" });
async function recovery() {
  const page = await browser.newPage({
    baseURL: base,
    reducedMotion: "reduce",
  });
  await page.addInitScript(() => {
    if (location.protocol !== "file:") {
      localStorage.setItem("campus-statistics", "no");
    }
    const timer = window.setTimeout;
    window.setTimeout = (fn, ms, ...args) =>
      timer(fn, window.testTimeout && ms === 120000 ? 500 : ms, ...args);
  });
  const origin = "/tour/#landmark=entrance";
  const enter = page.locator(".game-confirm button").last();
  const ready = () => page.locator("html[data-ready=yes]").waitFor();
  await page.goto(origin);
  await page.locator("[data-detail-status=ready]").waitFor();
  await page.locator(".viewer-game").click();
  const status = page.locator(".game-confirm [role=status]");
  const metadata = "**/game/game-support.json";
  async function fail(pattern, handler, text) {
    await page.route(pattern, handler, { times: 1 });
    await enter.click();
    await status.filter({ hasText: text }).waitFor({ timeout: 8000 });
    assert.equal(page.url(), base + origin);
  }
  await page.context().setOffline(true);
  await enter.click();
  await status.filter({ hasText: "连接失败" }).waitFor();
  await page.context().setOffline(false);
  await fail(metadata, (r) => r.fulfill({ status: 404 }), "尚未上线");
  await fail(metadata, (r) => r.fulfill({ status: 503 }), "不可用");
  await fail(
    metadata,
    (r) => r.fulfill({ json: { ...support, version: 0 } }),
    "版本不匹配",
  );
  await page.evaluate(() => window.testTimeout = true);
  await fail(metadata, () => {}, "超时");
  await page.evaluate(() => window.testTimeout = false);
  await fail("**/game/", (r) => r.abort("connectionreset"), "中断");
  await fail("**/game/", (r) => r.fulfill({ body: "truncated" }), "中断");
  await enter.click();
  await ready();
  assert.equal(
    await page.evaluate(() =>
      performance.getEntriesByType("navigation")[0].workerStart > 0
    ),
    true,
  );
  const loaded = downloads;
  await page.locator("#where").click();
  await page.locator(".tour-links a").first().click();
  await page.locator("[data-view=entrance][data-detail-status=ready]")
    .waitFor();
  await page.locator(".viewer-game").click();
  await enter.click();
  await page.waitForURL("/game/?lang=zh#landmark=entrance");
  await ready();
  assert.equal(downloads, loaded, "return visits must reuse the verified game");
  await page.reload();
  await ready();
  await page.locator("#where").click();
  assert.equal(
    await page.locator(".tour-links a").first().getAttribute("href"),
    origin,
  );
  await page.goBack();
  await page.locator("[data-view=entrance][data-detail-status=ready]")
    .waitFor();
  await page.goForward();
  await ready();
  await page.evaluate(() => location.hash = "");
  await page.waitForFunction(() =>
    typeof campusTour !== "undefined" && !campusTour.request.origin &&
    document.documentElement.dataset.ready
  );
  await page.locator("#where").click();
  assert.equal(await page.getByText("回到出发地").count(), 0);
  await page.goto("/game/?lang=en#landmark=bad");
  await ready();
  assert.ok(await page.evaluate(() => !!campusTour.warning));
  await page.context().setOffline(true);
  await page.goto(pathToFileURL(resolve(dist, "index.html")).href);
  await ready();
  assert.ok(await page.locator("#guideLabel").isHidden());
  await page.context().setOffline(false);
  await page.addInitScript(() => {
    if (location.pathname === "/game/") {
      HTMLCanvasElement.prototype.getContext = () => null;
    }
  });
  await page.goto("/game/?lang=en#landmark=library");
  await page.locator("html[data-error]").waitFor();
  await page.locator("#guideFallback").click();
  await page.locator("[data-view=library][data-detail-status=ready]").waitFor();
  await page.close();
  console.log("Recovery, history, standalone and initialization fallback OK");
}
try {
  await recovery();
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
        const before = downloads;
        const errors = [];
        page.on("pageerror", (e) => errors.push(e.message));
        await page.addInitScript(() =>
          localStorage.setItem("campus-statistics", "no")
        );
        let requests = 0;
        page.on("request", (request) => {
          if (new URL(request.url()).pathname.startsWith("/game/")) requests++;
        });
        await page.addInitScript(() => {
          new MutationObserver(() => {
            if (document.documentElement?.dataset.ready && !window.firstSpawn) {
              const d = frame();
              window.firstSpawn = [d[128], d[129], d[74]];
            }
          }).observe(document, {
            attributes: true,
            subtree: true,
            attributeFilter: ["data-ready"],
          });
        });
        const origin = path + "#landmark=" + id;
        await page.goto(origin);
        await page.locator("[data-detail-status=ready]").waitFor();
        await activate(page.locator(".viewer-game"));
        const dialog = page.locator(".game-confirm");
        await activate(dialog.locator("button").first());
        assert.equal(requests, 0);
        assert.equal(page.url(), base + origin);
        assert.ok(
          await page.locator(".viewer-game").evaluate((a) =>
            a === document.activeElement
          ),
        );
        await activate(page.locator(".viewer-game"));
        if (id === "entrance" && Deno.env.get("BRIDGE_SHOTS")) {
          await page.screenshot({
            path: `${Deno.env.get("BRIDGE_SHOTS")}/${lang}-${mobile}.png`,
          });
        }
        await activate(dialog.locator("button").last());
        await page.waitForURL("/game/?lang=" + lang + "#landmark=" + id);
        await page.locator("html[data-ready=yes]").waitFor();
        assert.ok(
          await page.evaluate((id) => {
            const [x, y, first] = window.firstSpawn;
            const { marker } = campusTour.stops.find((s) => s.id === id);
            return first === 1 && Math.hypot(x - marker.x, y - marker.y) < 1;
          }, id),
        );
        await activate(page.locator("#where"));
        const links = page.locator(".tour-links a");
        assert.equal(await links.first().getAttribute("href"), origin);
        await activate(page.locator("#body .wide"));
        await activate(page.locator("#compass"));
        await activate(page.locator("#mapTour"));
        assert.equal(await links.first().getAttribute("href"), origin);
        await activate(page.locator("#body .wide"));
        await activate(page.locator("#compass"));
        const other = id === "lake" ? "entrance" : "lake";
        const position = await page.evaluate((target) => {
          const point = campusTour.stops.find((s) => s.id === target);
          const { x, y } = ui.atlas.markers.find((m) =>
            m.p.id === point.marker.id
          );
          return { x, y };
        }, other);
        const chart = page.locator("#chart");
        if (mobile) {
          await chart.tap({ position });
          await page.locator("#pin").waitFor();
          await chart.tap({ position });
        } else await chart.click({ position });
        await page.waitForFunction((target) => {
          const { marker } = campusTour.stops.find((s) => s.id === target);
          const d = frame();
          return Math.hypot(d[128] - marker.x, d[129] - marker.y) < 1;
        }, other);
        await activate(page.locator("#where"));
        if (id === "entrance" && Deno.env.get("BRIDGE_SHOTS")) {
          await page.screenshot({
            path: `${Deno.env.get("BRIDGE_SHOTS")}/card-${lang}-${mobile}.png`,
          });
        }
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
        assert.equal(downloads - before, 1);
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
