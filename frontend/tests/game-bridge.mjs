// Optional integration run with a sibling game build. Neither CI nor the site
// build needs the other repository, or the 90+ MiB game document.
import { pathToFileURL } from "node:url";
import { catalog } from "../scripts/export-tour.mjs";
import { Buffer } from "node:buffer";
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
for (const name of ["siteTheme.ts", "site.css"]) {
  const file = "src/themes/site/" + name;
  assert.equal(
    await Deno.readTextFile(resolve(dist, "../frontend", file)),
    await Deno.readTextFile(file),
    file,
  );
}
const html = await Deno.readFile(resolve(dist, "index.html"));
assert.equal(html.length, support.bytes);
assert.equal(
  Buffer.from(await crypto.subtle.digest("SHA-256", html)).toString("hex"),
  support.sha256,
);
let fault;
const { server, base } = await serve(
  "",
  resolve(dist, "index.html"),
  (res, bytes) => {
    if (fault === "partial") return res.write(bytes.subarray(0, 65536));
    if (fault === "digest") bytes[0] ^= 1;
    res.end(bytes);
  },
);
let downloads = 0;
server.on("request", (req) => {
  if (req.url.split("?")[0] === "/game/") downloads++;
});
const browser = await chromium.launch({ channel: "chromium" });
async function home(lang) {
  const en = lang === "en";
  const page = await browser.newPage({
    baseURL: base,
    reducedMotion: "reduce",
  });
  await page.addInitScript(() =>
    localStorage.setItem("campus-statistics", "no")
  );
  const path = en ? "/en/" : "/";
  await page.goto(path);
  await page.locator(".campus-actions .viewer-game").click();
  const dialog = page.locator(".game-confirm");
  assert.match(await dialog.innerText(), en ? /Outside Gate 1/ : /一号门外/);
  if (Deno.env.get("BRIDGE_SHOTS")) {
    await page.screenshot({
      path: Deno.env.get("BRIDGE_SHOTS") + "/home-" + lang + ".png",
    });
  }
  await dialog.locator("button").last().click();
  await page.locator("html[data-ready=yes]").waitFor();
  const { origin, player } = await page.evaluate(() => roam());
  assert.equal(origin, undefined);
  assert.equal(player.firstPerson, 0);
  assert.ok(Math.hypot(player.x + 65.92, player.y + 283.27) < 0.1);
  await page.locator("#where").click();
  assert.equal(
    await page.getByText(en ? "Back to start" : "回到出发地").count(),
    0,
  );
  await page.locator(".tour-links a").last().click();
  await page.waitForURL(path + "tour/");
  await page.locator("[data-view=overview][data-status=ready]").waitFor();
  await page.close();
  console.log("Home round trip", lang, "OK");
}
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
  const camera = async () => await page.locator("canvas").first().screenshot();
  const view = await camera();
  const history = await page.evaluate(
    () => [window.history.length, window.history.state],
  );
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
  await fail("**/game/", (r) => r.fulfill({ status: 404 }), "尚未上线");
  await fail("**/game/", (r) => r.fulfill({ status: 502 }), "不可用");
  await fail("**/game/", (r) => r.abort("connectionreset"), "中断");
  await fail("**/game/", (r) => r.fulfill({ body: "truncated" }), "中断");
  const retryError = async (text) => {
    await enter.click();
    await status.filter({ hasText: text }).waitFor({ timeout: 10000 });
  };
  await page.evaluate(() => {
    const open = caches.open;
    caches.open = () => {
      caches.open = open;
      return Promise.reject(new DOMException("blocked"));
    };
  });
  await retryError("本地缓存");
  fault = "digest";
  await retryError("版本不匹配");
  fault = undefined;
  await page.evaluate(() => {
    const put = Cache.prototype.put;
    Cache.prototype.put = () => {
      Cache.prototype.put = put;
      return Promise.reject(new DOMException("quota"));
    };
  });
  await retryError("本地缓存");
  fault = "partial";
  const started = page.waitForResponse((r) => r.url() === base + "/game/");
  const stopped = page.waitForEvent(
    "requestfailed",
    (r) => r.url() === base + "/game/",
  );
  await enter.click();
  await started;
  await page.locator(".game-confirm button").first().click();
  await stopped;
  fault = undefined;
  assert.equal(page.url(), base + origin);
  assert.deepEqual(
    await page.evaluate(() => [window.history.length, window.history.state]),
    history,
  );
  assert.ok(await page.locator(".viewer-game:focus").count());
  assert.ok(view.equals(await camera()), "camera moved on cancellation");
  assert.equal(
    await page.evaluate(async () => !!await caches.match("/game/")),
    false,
  );
  await page.locator(".viewer-game").click();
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
    typeof roam !== "undefined" && !roam().origin &&
    document.documentElement.dataset.ready
  );
  await page.locator("#where").click();
  assert.equal(await page.getByText("回到出发地").count(), 0);
  await page.goto("/game/?lang=en#landmark=bad");
  await ready();
  assert.ok(await page.evaluate(() => !!roam().warning));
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
  await home("zh");
  await home("en");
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
              window.firstSpawn = roam().player;
            }
          }).observe(document, {
            attributes: true,
            subtree: true,
            attributeFilter: ["data-ready"],
          });
        });
        const origin = path + "#landmark=" + id;
        await page.addInitScript(
          (theme) => localStorage.setItem("campus-theme", theme),
          mobile ? "dark" : "light",
        );
        await page.goto(origin);
        await page.locator("[data-detail-status=ready]").waitFor();
        await activate(page.locator(".viewer-game"));
        const dialog = page.locator(".game-confirm");
        if (id === "nanming") {
          assert.match(
            await dialog.innerText(),
            lang === "zh" ? /第一人称/ : /first person/,
          );
        }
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
        assert.equal(
          await page.evaluate(() =>
            getComputedStyle(document.documentElement).colorScheme
          ),
          mobile ? "dark" : "light",
        );
        assert.ok(
          await page.evaluate((id) => {
            const { x, y, firstPerson: first } = window.firstSpawn;
            const marker = roam().stops.find((s) => s.id === id);
            return first === 1 && Math.hypot(x - marker.x, y - marker.y) < 1;
          }, id),
        );
        const state = () =>
          page.evaluate(() => {
            const {
              player: { x, y, z, yaw, firstPerson },
              keys,
              steer,
              looking,
              origin,
            } = roam();
            return { x, y, z, yaw, firstPerson, keys, steer, looking, origin };
          });
        const beforePanel = await state();
        await activate(page.locator("#where"));
        const links = page.locator(".tour-links a");
        assert.equal(await links.first().getAttribute("href"), origin);
        if (!mobile && id === "entrance") {
          await page.keyboard.down("w");
          await page.keyboard.press("v");
          for (const key of ["Tab", "Shift+Tab"]) {
            for (let i = 0; i < 6; i++) {
              await page.keyboard.press(key);
              assert.ok(await page.locator("#sheet :focus").count());
            }
          }
          await page.keyboard.up("w");
        }
        await activate(page.locator("#body .wide button"));
        assert.ok(await page.locator("#game:focus").count());
        assert.deepEqual(await state(), beforePanel);
        await activate(page.locator("#compass"));
        await activate(page.locator("#mapTour"));
        assert.equal(await links.first().getAttribute("href"), origin);
        await activate(page.locator("#body .wide"));
        await activate(page.locator("#compass"));
        const other = id === "lake" ? "entrance" : "lake";
        const position = await page.evaluate((target) => {
          return roam().stops.find((s) => s.id === target).pin;
        }, other);
        const chart = page.locator("#chart");
        if (mobile) {
          await chart.tap({ position });
          await page.locator("#pin").waitFor();
          await chart.tap({ position });
        } else await chart.click({ position });
        await page.waitForFunction((target) => {
          const marker = roam().stops.find((s) => s.id === target);
          const d = roam().player;
          return Math.hypot(d.x - marker.x, d.y - marker.y) < 1;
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
