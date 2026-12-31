// Optional integration run. The ordinary site build never reads the game repo.
import { pathToFileURL } from "node:url";
import { catalog } from "../scripts/export-tour.mjs";
import { models, world } from "../scripts/export-world.mjs";
import { Buffer } from "node:buffer";
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { chromium } from "playwright";
import support from "../src/scenes/game-support.json" with { type: "json" };
import { serve } from "./static-server.mjs";

const [dist] = Deno.args;
if (!dist) throw new Error("Pass the path to the game dist directory");
const streamed = support.version === 2;
const online = streamed ? resolve(dist, "online") : resolve(dist);
const offline = resolve(dist, streamed ? "offline.html" : "index.html");
const plane = streamed ? "z" : "y";
const readJson = async (path) => JSON.parse(await Deno.readTextFile(path));
const sha256 = async (bytes) =>
  Buffer.from(await crypto.subtle.digest("SHA-256", bytes)).toString("hex");
assert.deepEqual(
  await readJson(resolve(online, "game-support.json")),
  support,
);
assert.deepEqual(
  await readJson(resolve(dist, "../src/game/tour-v1.json")),
  catalog,
);
const html = await Deno.readFile(resolve(online, "index.html"));
assert.equal(html.length, support.bytes);
assert.equal(await sha256(html), support.sha256);
const startupZones = {};
const tourBytes = {};
if (streamed) {
  const source = resolve(dist, "../src/world");
  assert.deepEqual(await readJson(resolve(source, "landmarks.json")), world);
  const expected = await models();
  assert.deepEqual(await readJson(resolve(source, "models.json")), expected);
  const data = new TextDecoder().decode(html).match(
    /<script id="catalog" type="application\/json">(.+?)<\/script>/s,
  );
  const { assets, initial, landmarks } = JSON.parse(data[1]);
  assert.deepEqual(landmarks, world.landmarks);
  const runtime = await Deno.readFile(resolve(online, assets.runtime.path));
  assert.equal(assets.runtime.bytes, runtime.length);
  assert.equal(assets.runtime.sha256, await sha256(runtime));
  for (const { path, bytes, sha256: digest } of expected.models) {
    const zone = path.match(/guiyang-(.*)\.glb$/)[1];
    const model = assets[zone === "yizhong" ? "base" : zone];
    const file = resolve(online, model.path);
    assert.equal(model.sha256, digest, path);
    assert.equal(model.bytes, bytes, path);
    assert.equal(await sha256(await Deno.readFile(file)), digest, path);
  }
  const startupBytes = {};
  for (const id of ["default", ...support.landmarks]) {
    const zone = id === "default"
      ? "plaza"
      : landmarks.find((s) => s.id === id).zone;
    startupZones[id] = zone;
    tourBytes[id] = assets.base.bytes + assets[zone].bytes;
    startupBytes[id] = html.length + assets.runtime.bytes + assets.base.bytes +
      assets[zone].bytes;
  }
  assert.deepEqual(initial, startupZones);
  assert.deepEqual(support.startupBytes, startupBytes);
}
for (const name of ["siteTheme.ts", "site.css"]) {
  const file = "src/themes/site/" + name;
  assert.equal(
    await Deno.readTextFile(resolve(dist, "../frontend", file)),
    await Deno.readTextFile(file),
    file,
  );
}
let fault;
const { server, base } = await serve(
  "",
  online,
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
const browser = await chromium.launch(
  Deno.env.get("CI") ? {} : { channel: "chromium" },
);
async function checkSizes(dialog, id) {
  const text = await dialog.innerText();
  const mib = (bytes) => (bytes / 1048576).toFixed(1) + " MiB";
  assert.ok(text.includes(mib(support.bytes)), "entry file size");
  if (streamed) {
    assert.ok(text.includes(mib(support.startupBytes[id])), id);
    assert.match(text, /按需加载|load as you move/);
  }
}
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
  await checkSizes(dialog, "default");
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
  const [x, z] = streamed ? [297.824, 570.308] : [-65.92, -283.27];
  assert.ok(Math.hypot(player.x - x, player[plane] - z) < 0.1);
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
  // Exercise a user-adjusted view. Compare the projected positions exactly:
  // WebGPU may dither a few pixels even when the camera has not moved.
  const camera = () =>
    page.locator(".viewer-pin:visible").evaluateAll((pins) =>
      pins.map(({ dataset, style }) => [
        dataset.landmark,
        style.left,
        style.top,
        style.getPropertyValue("--bearing"),
      ])
    );
  const yiqun = page.locator("[data-landmark=admin]");
  await yiqun.waitFor();
  const start = await yiqun.evaluate((pin) => pin.style.left);
  await page.locator(".viewer-stage").press("ArrowRight");
  await page.waitForFunction(
    (x) => document.querySelector("[data-landmark=admin]").style.left !== x,
    start,
  );
  const view = await camera();
  assert.ok(view.length >= 4);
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
  if (streamed) {
    await fail(
      metadata,
      (r) => r.fulfill({ json: { ...support, startupBytes: {} } }),
      "版本不匹配",
    );
  }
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
  assert.deepEqual(await camera(), view, "camera moved on cancellation");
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
  await page.goto(pathToFileURL(offline).href);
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

async function damagedModel() {
  const page = await browser.newPage({ baseURL: base });
  await page.route("**/game/assets/guiyang-yizhong.*.glb", async (route) => {
    const body = await (await route.fetch()).body();
    body[body.length - 1] ^= 1;
    await route.fulfill({ body });
  }, { times: 1 });
  await page.goto("/game/?lang=zh#landmark=entrance");
  await page.locator("html[data-error]").waitFor();
  assert.equal(await page.locator("html[data-ready=yes]").count(), 0);
  assert.ok(await page.locator("#guideFallback").isVisible());
  await page.locator("#reload").click();
  await page.locator("html[data-ready=yes]").waitFor();
  assert.equal(await page.evaluate(() => roam().origin), "entrance");
  await page.close();
  console.log("Damaged model rejected and fresh retry OK");
}

try {
  await recovery();
  if (streamed) await damagedModel();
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
              const frame = roam();
              window.firstSpawn = { ...frame.player };
              window.reused = frame.assets?.cache;
              window.firstLoaded = frame.assets?.loaded?.slice();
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
        await checkSizes(dialog, id);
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
        if (streamed) {
          assert.equal(await page.evaluate(() => window.reused), tourBytes[id]);
          assert.deepEqual(
            (await page.evaluate(() => window.firstLoaded)).sort(),
            ["base", startupZones[id]].sort(),
          );
        }
        assert.equal(
          await page.evaluate(() =>
            getComputedStyle(document.documentElement).colorScheme
          ),
          mobile ? "dark" : "light",
        );
        assert.ok(
          await page.evaluate(({ id, plane }) => {
            const first = window.firstSpawn;
            const marker = roam().stops.find((s) => s.id === id);
            return first.firstPerson === 1 &&
              Math.hypot(first.x - marker.x, first[plane] - marker[plane]) < 1;
          }, { id, plane }),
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
        if (streamed && id === "entrance" && Deno.env.get("BRIDGE_SHOTS")) {
          await page.screenshot({
            path: `${Deno.env.get("BRIDGE_SHOTS")}/map-${lang}-${mobile}.png`,
          });
        }
        if (mobile) {
          await chart.tap({ position });
          await page.locator("#pin").waitFor();
          await chart.tap({ position });
        } else await chart.click({ position });
        await page.waitForFunction(({ target, plane }) => {
          const marker = roam().stops.find((s) => s.id === target);
          const d = roam().player;
          return Math.hypot(d.x - marker.x, d[plane] - marker[plane]) < 1;
        }, { target: other, plane });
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
