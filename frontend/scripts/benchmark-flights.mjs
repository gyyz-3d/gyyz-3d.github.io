// Sample animation-frame intervals only during camera motion. Do not mix
// these with UI-ready timings, which are measured with reduced motion.
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { serve } from "../tests/static-server.mjs";

async function sample(browser, baseURL, mobile) {
  const page = await browser.newPage({
    baseURL,
    reducedMotion: "no-preference",
    viewport: mobile
      ? { width: 390, height: 844 }
      : { width: 1440, height: 900 },
    deviceScaleFactor: mobile ? 2 : 1,
    isMobile: mobile,
    hasTouch: mobile,
  });
  try {
    await page.goto("/tour/");
    await page.locator("[data-view=overview][data-status=ready]").waitFor();
    const intervals = [];
    for (const id of ["east", "basketball", "west", "east"]) {
      const frames = await page.evaluate(async (id) => {
        const stage = document.querySelector(".viewer-stage");
        const canvas = stage.querySelector("canvas");
        const samples = [];
        let minRatio = Infinity;
        const start = performance.now();
        let last;
        location.hash = "landmark=" + id;
        while (performance.now() - start < 5000) {
          const now = await new Promise(requestAnimationFrame);
          if (last !== undefined) samples.push(now - last);
          const ratio = canvas.width / canvas.clientWidth;
          if (stage.hasAttribute("data-moving")) {
            minRatio = Math.min(minRatio, ratio);
            last = now;
          } else if (last !== undefined) {
            return { samples, minRatio, ratio };
          }
        }
        throw new Error("Missing or incomplete flight to " + id);
      }, id);
      assert.ok(frames.samples.length);
      const ratio = mobile ? 2 : 1;
      assert.ok(Math.abs(frames.ratio - ratio) < 0.01, "sharp resting frame");
      assert.ok(
        Math.abs(frames.minRatio - Math.min(ratio, 1.25)) < 0.01,
        "flight resolution",
      );
      intervals.push(...frames.samples);
      await page
        .locator(`[data-view="${id}"][data-detail-status=ready]`)
        .waitFor();
    }
    return intervals;
  } finally {
    await page.close();
  }
}

const { server, base } = await serve();
try {
  const browser = await chromium.launch();
  try {
    console.log("Chromium", browser.version());
    for (const mobile of [false, true]) {
      const values = [];
      for (let run = 0; run < 5; run++) {
        values.push(...(await sample(browser, base, mobile)));
      }
      values.sort((a, b) => a - b);
      const percentile = (p) =>
        values[Math.ceil(values.length * p) - 1].toFixed(1);
      console.log(
        mobile ? "Mobile" : "Desktop",
        values.length,
        "intervals (ms)",
        "p50",
        percentile(0.5),
        "p95",
        percentile(0.95),
        "max",
        percentile(1),
      );
    }
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
