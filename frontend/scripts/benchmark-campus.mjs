// Run pixi run benchmark [screenshot-prefix] from the repository root.
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { serve } from "../tests/static-server.mjs";

const prefix = process.argv[2];
const delayed = process.env.SLOW_GLB === "1";
const runs = 5;

// Take both timestamps inside the browser, excluding Playwright's actionability
// checks and polling. Measure UI readiness independently of GPU completion.
function observeViewer() {
  let start = 0;
  let view = "overview";
  window.samples = [];
  document.addEventListener(
    "click",
    (event) => {
      const button = event.target.closest(
        "button[data-landmark], [data-result]",
      );
      if (!button) return;
      start = performance.now();
      view = button.dataset.landmark ?? button.dataset.result;
    },
    true,
  );
  new MutationObserver(() => {
    if (!view) return;
    const body = document.querySelector(".viewer-body[data-status=ready]");
    if (body?.dataset.view !== view) return;
    if (view !== "overview" && body.dataset.detailStatus !== "ready") return;
    const ready = performance.now();
    const files = performance
      .getEntriesByType("resource")
      .filter(
        (r) =>
          r.startTime >= start && new URL(r.name).pathname.endsWith(".glb"),
      );
    window.samples.push({
      view,
      backend: body.querySelector("canvas").dataset.backend,
      readyMs: ready - start,
      requests: files.length,
      modelBytes: files.reduce((sum, f) => sum + f.encodedBodySize, 0),
      downloadMs: files.reduce((sum, f) => sum + f.duration, 0),
    });
    view = undefined;
  }).observe(document, {
    subtree: true,
    attributeFilter: ["data-status", "data-view", "data-detail-status"],
  });
}

async function visit(browser, baseURL, mobile, capture, old = false) {
  const context = await browser.newContext({
    baseURL,
    reducedMotion: "reduce",
    colorScheme: "light",
    viewport: mobile
      ? { width: 390, height: 844 }
      : { width: 1440, height: 900 },
    isMobile: mobile,
    hasTouch: mobile,
    deviceScaleFactor: mobile ? 2 : 1,
  });
  try {
    await context.addInitScript(() =>
      localStorage.setItem("campus-statistics", "no")
    );
    await context.addInitScript(observeViewer);
    const page = await context.newPage();
    // Approximate time to receive a whole model at 10 Mbit/s plus 50 ms RTT.
    // JS, images and HTML remain local. This does not simulate streaming.
    if (delayed) {
      await page.route(
        (url) => url.pathname.endsWith(".glb"),
        async (route) => {
          const response = await route.fetch();
          const bytes = Number(response.headers()["content-length"]);
          await new Promise((resolve) =>
            setTimeout(resolve, 50 + (bytes * 8) / 10_000)
          );
          await route.fulfill({ response });
        },
      );
    }
    const click = (selector) =>
      mobile ? page.locator(selector).tap() : page.locator(selector).click();
    const shot = async (id) => {
      if (!capture) return;
      await page.screenshot({
        path: `${prefix}-${mobile ? "mobile" : "desktop"}-${id}.png`,
      });
    };
    await page.goto(old ? "/old/tour/" : "/tour/");
    await page.waitForFunction(() => window.samples.length === 1);
    await shot("overview");
    await click(old ? "button[data-pin=river]" : "button[data-pin=study]");
    const stops = old
      ? ["yizhong-bridge", "old-gate", "yizhong-bridge"]
      : ["entrance", "dezhong", "entrance"];
    for (const [index, id] of stops.entries()) {
      await click(`button[data-landmark=${id}]`);
      await page.waitForFunction((n) => window.samples.length === n, index + 2);
      if (index < 2) await shot(id);
    }
    if (old) return await page.evaluate(() => window.samples);
    if (capture) {
      await click("button[data-closeup=false]");
      await page
        .locator(
          ".viewer-body[data-view=spring-fruit][data-status=ready][data-detail-status=ready]",
        )
        .waitFor();
      await shot("sculpture");
    }
    // Search crosses visitor areas without resetting the decoded model cache.
    for (
      const [id, query] of [
        ["east", "小田径场"],
        ["basketball", "篮球场"],
        ["west", "大田径场"],
        ["history", "校史墙与模范门"],
        ["mofan", "模范门"],
        ["intl-services", "国际部超市"],
        ["intl-gate", "国际部门廊"],
        ["dezhong", "德忠楼"],
        ["east", "小田径场"],
        ["academy", "正本书院"],
        ["bi-garden", "苾园桃李"],
        ["spring-fruit", "春华秋实"],
        ["zhuguang", "筑光早樱"],
        ["yiqi", "逸栖晓月"],
        ["changhong-boya", "长虹博雅"],
        ["lake", "丫丫湖光"],
        ["centenary", "百年之娇"],
      ]
    ) {
      await click("[data-tour-search]");
      await page.getByRole("combobox").fill(query);
      await click(`[data-result=${id}]`);
      await page.waitForFunction(
        (id) => window.samples.at(-1)?.view === id,
        id,
      );
      await shot(id);
    }
    return await page.evaluate(() => window.samples);
  } finally {
    await context.close();
  }
}

const { server, base } = await serve();
try {
  const browser = await chromium.launch();
  try {
    console.log(delayed ? "Local + GLB delay (10 Mbit/s, 50 ms)" : "Local");
    for (const mobile of [false, true]) {
      for (
        const path of [
          "/",
          "/guides/nanming-lake/",
          "/old/",
          "/guides/xingtan-memory/",
        ]
      ) {
        const timings = [];
        for (let n = 0; n < runs; n++) {
          const page = await browser.newPage({
            baseURL: base,
            viewport: mobile
              ? { width: 390, height: 844 }
              : { width: 1440, height: 900 },
          });
          await page.goto(path);
          await page.evaluate(() => document.fonts.ready);
          const result = await page.evaluate(() => ({
            load: performance.getEntriesByType("navigation")[0].loadEventEnd,
            model: performance
              .getEntriesByType("resource")
              .some((e) => e.name.includes("/campus-preview/")),
          }));
          assert.equal(result.model, false);
          timings.push(result.load);
          await page.close();
        }
        console.log(
          mobile ? "mobile" : "desktop",
          path,
          "median load (ms)",
          timings.sort((a, b) => a - b)[2],
        );
      }
      for (const old of [false, true]) {
        console.log(old ? "Xingtan" : "Guanshanhu");
        const samples = [];
        for (let i = 0; i < runs; i++) {
          samples.push(await visit(browser, base, mobile, false, old));
        }
        console.log(
          mobile ? "Mobile" : "Desktop",
          "medians over",
          runs,
          "fresh contexts",
        );
        console.table(
          samples[0].map((row, index) => {
            for (const trial of samples) {
              for (const key of ["view", "backend", "requests", "modelBytes"]) {
                assert.equal(
                  trial[index][key],
                  row[key],
                  `Inconsistent ${key} at ${row.view}`,
                );
              }
            }
            const median = (key) => {
              const values = samples
                .map((trial) => trial[index][key])
                .sort((a, b) => a - b);
              return +values[Math.floor(runs / 2)].toFixed(2);
            };
            return {
              ...row,
              readyMs: median("readyMs"),
              downloadMs: median("downloadMs"),
            };
          }),
        );
      }
      if (prefix) await visit(browser, base, mobile, true);
    }
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
