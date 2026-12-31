import { chromium } from "playwright";
import { resolve } from "node:path";
import assert from "node:assert/strict";
import support from "../src/scenes/game-support.json" with { type: "json" };
import { serve } from "./static-server.mjs";

const [dist, oldSite, oldGame] = Deno.args;
if (!dist || Boolean(oldSite) !== Boolean(oldGame)) {
  throw new Error("Pass game/dist [previous-site/out previous-game/dist]");
}
const mobile = Deno.env.get("BRIDGE_MOBILE") === "1";
const withRSS = Deno.env.get("BRIDGE_RSS") === "1";
const viewport = mobile
  ? { width: 375, height: 812 }
  : { width: 1280, height: 720 };
const mib = (bytes) => Math.round(bytes / 1048576 * 10) / 10;

// A dedicated browser per release keeps old tabs and worker processes out
// of the new sample. RSS includes shared mappings and is not GPU memory.
async function rendererMemory(session) {
  const { processInfo } = await session.send("SystemInfo.getProcessInfo");
  const ids = processInfo.filter((p) => p.type === "renderer").map((p) => p.id);
  const result = await new Deno.Command("ps", {
    args: ["-o", "rss=", "-p", ids.join(",")],
  }).output();
  assert.ok(result.success, new TextDecoder().decode(result.stderr));
  const rss = new TextDecoder().decode(result.stdout).trim().split(/\s+/).map(
    Number,
  );
  return {
    rendererProcesses: rss.length,
    rendererRssMiB: mib(rss.reduce((sum, kb) => sum + kb, 0) * 1024),
  };
}

async function measure(label, output, game, release) {
  const browser = await chromium.launch(
    Deno.env.get("CI") ? {} : { channel: "chromium" },
  );
  console.log(
    label,
    browser.version(),
    mobile ? "emulated touch" : "desktop",
    viewport,
  );
  const { server, base } = await serve("", game, undefined, output);
  const page = await browser.newPage({
    baseURL: base,
    reducedMotion: "reduce",
    viewport,
    isMobile: mobile,
    hasTouch: mobile,
  });
  await page.addInitScript(() => {
    localStorage.setItem("campus-statistics", "no");
    // A browser-side timestamp avoids Playwright polling delays across navigation.
    const now = () => performance.timeOrigin + performance.now();
    if (location.pathname === "/game/") {
      const observer = new MutationObserver(() => {
        if (document.documentElement.dataset.ready !== "yes") return;
        window.playableMs = Math.round(
          now() - Number(sessionStorage.confirmed),
        );
        // Keep the exact ready boundary. Playwright may resume after the
        // streamer has already fetched its first neighbouring detail.
        window.reusedBytes = window.campus?.source.stats.cache ?? 0;
        window.startupPaths = performance.getEntriesByType("resource")
          .map((entry) => new URL(entry.name).pathname)
          .filter((path) => path.startsWith("/game/assets/"));
        observer.disconnect();
      });
      observer.observe(document, {
        attributes: true,
        subtree: true,
        attributeFilter: ["data-ready"],
      });
    } else {
      document.addEventListener("click", (event) => {
        if (event.target.closest(".game-confirm button")) {
          sessionStorage.confirmed = now();
        }
      }, true);
    }
  });
  const client = await page.context().newCDPSession(page);
  const processes = withRSS && await browser.newBrowserCDPSession();
  const memory = async () => {
    await client.send("HeapProfiler.collectGarbage");
    const { usedSize, backingStorageSize } = await client.send(
      "Runtime.getHeapUsage",
    );
    return {
      jsMiB: mib(usedSize),
      backingMiB: mib(backingStorageSize),
      ...(processes && await rendererMemory(processes)),
    };
  };

  // Count real server responses. The worker navigation is a local cache hit.
  const files = [];
  const models = new Set();
  let gameRequests = 0;
  server.on("request", (req, res) => {
    const path = new URL(req.url, base).pathname;
    if (path.startsWith("/game/")) {
      gameRequests++;
      if (path === "/game/game-support.json") return;
      res.once("finish", () => {
        files.push({
          path,
          status: res.statusCode,
          bytes: Number(res.getHeader("Content-Length")),
        });
      });
    } else if (path.endsWith(".glb")) models.add(path.split("/").pop());
  });

  const tour = () =>
    page.locator("[data-view=entrance][data-detail-status=ready]").waitFor();
  const times = [];
  const bytes = (list = files) =>
    list.reduce((sum, file) => sum + file.bytes, 0);
  let coldBytes;
  const allowed = new Map([["/game/", release.bytes]]);
  try {
    await page.goto("/tour/#landmark=entrance");
    await tour();
    console.log(label, "initial tour", await memory());
    for (let i = 0; i < 5; i++) {
      await page.locator(".viewer-game").click();
      if (!i) assert.equal(gameRequests, 0);
      const start = performance.now();
      await page.locator(".game-confirm button").last().click();
      await page.locator("html[data-ready=yes]").waitFor();
      const ms = Math.round(performance.now() - start);
      if (!i) {
        const startup = await page.evaluate(() => window.startupPaths);
        coldBytes = bytes(
          files.filter((file) =>
            file.path === "/game/" || startup.includes(file.path)
          ),
        );
        if (release.version === 2) {
          const catalog = await page.evaluate(() =>
            window.campus.catalog.assets
          );
          const required = ["runtime", "base", "plaza"].map((id) =>
            "/game/" + catalog[id].path
          );
          const reused = await page.evaluate(() => window.reusedBytes);
          // A saved baseline may already support shared tour GLBs.
          if (label === "current" || reused > 0) {
            assert.deepEqual(startup, [required[0]]);
            assert.equal(reused, catalog.base.bytes + catalog.plaza.bytes);
          } else assert.deepEqual(startup.sort(), required.sort());
          assert.equal(coldBytes + reused, release.startupBytes.entrance);
          // After readiness the plaza streams pedestrians and terrain shading.
          // These are never part of the startup set checked above.
          const allowedIds = new Set([
            "runtime",
            ...(reused ? [] : ["base", "plaza"]),
            "thread",
            "walker",
            "shade",
            "spring-fruit",
            "courts",
            "details-plaza",
            "details-spring-fruit",
            "details-courts",
          ]);
          for (const [id, asset] of Object.entries(catalog)) {
            if (allowedIds.has(id)) {
              allowed.set("/game/" + asset.path, asset.bytes);
            }
          }
        } else assert.equal(coldBytes, release.bytes);
      }
      const playableMs = await page.evaluate(() => window.playableMs);
      assert.ok(playableMs > 0 && playableMs <= ms + 1);
      const gameMemory = await memory();
      times.push({ ms, playableMs, ...gameMemory });
      // Observe nearby zones after the cold sample without adding the
      // observation window to launch timing or the warm memory samples.
      if (!i) await page.waitForTimeout(2000);
      await page.locator("#where").click();
      await page.locator(".tour-links a").first().click();
      await tour();
      console.log(JSON.stringify({
        label,
        round: i + 1,
        ms,
        playableMs,
        game: gameMemory,
        tour: await memory(),
        downloads: files.filter((f) => f.path === "/game/").length,
        coldBytes,
        postReadyBytes: bytes() - coldBytes,
        bytesServed: bytes(),
      }));
    }
    console.log(label, "game files", files, "tour models", [...models]);
    const paths = files.map((f) => f.path);
    assert.ok(files.every((f) => f.status === 200 && f.bytes > 0));
    assert.equal(paths.filter((p) => p === "/game/").length, 1);
    assert.equal(new Set(paths).size, paths.length, "duplicate game download");
    for (const file of files) {
      assert.equal(file.bytes, allowed.get(file.path), file.path);
    }
    assert.deepEqual([...models].sort(), [
      "guiyang-plaza.glb",
      "guiyang-yizhong.glb",
    ]);
    const [cold, ...warm] = times;
    const median = (key) => {
      const values = warm.map((sample) => sample[key]).sort((a, b) => a - b);
      return (values[1] + values[2]) / 2;
    };
    return {
      coldBytes,
      postReadyBytes: bytes() - coldBytes,
      coldMs: cold.ms,
      warmMedianMs: median("ms"),
      coldPlayableMs: cold.playableMs,
      warmPlayableMedianMs: median("playableMs"),
      warmJsMedianMiB: median("jsMiB"),
      warmBackingMedianMiB: median("backingMiB"),
      ...(withRSS && { warmRendererRssMedianMiB: median("rendererRssMiB") }),
    };
  } finally {
    await browser.close();
    server.close();
  }
}

const baseline = async () =>
  oldSite && await measure(
    "baseline",
    resolve(oldSite),
    resolve(oldGame),
    JSON.parse(await Deno.readTextFile(resolve(oldGame, "game-support.json"))),
  );
const current = () =>
  measure(
    "current",
    resolve("out"),
    support.version === 2 ? resolve(dist, "online") : resolve(dist),
    support,
  );
// Alternate order across runs without measuring two browsers concurrently.
const reverse = Deno.env.get("BRIDGE_CURRENT_FIRST") === "1";
const { before, after } = reverse
  ? { after: await current(), before: await baseline() }
  : { before: await baseline(), after: await current() };
console.log("Current", after);
if (before) {
  const ratios = Object.entries(before).filter(([key]) => after[key] > 0).map((
    [key, value],
  ) => [
    key,
    Number((value / after[key]).toFixed(2)),
  ]);
  console.log(
    "Baseline",
    before,
    "baseline/current",
    Object.fromEntries(ratios),
  );
}
