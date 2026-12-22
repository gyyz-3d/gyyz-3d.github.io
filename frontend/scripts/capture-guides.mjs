// Refresh reviewed source images from a working export, independently of build.
import { chromium } from "playwright";
import sharp from "sharp";
import { mkdir } from "node:fs/promises";
import { serve } from "../tests/static-server.mjs";
const { server, base } = await serve();
const browser = await chromium.launch();
try {
  await mkdir("src/content/photos", { recursive: true });
  const page = await browser.newPage({
    baseURL: base,
    viewport: { width: 1536, height: 940 },
    reducedMotion: "reduce",
    colorScheme: "light",
  });
  await page.addInitScript(() =>
    localStorage.setItem("campus-statistics", "no")
  );
  for (
    const id of [
      "lake",
      "dezhong",
      "yizhong-bridge",
      "spring-fruit",
      "old-fountain",
      "nanming",
      "old-main",
      "library",
    ]
  ) {
    const old = id.startsWith("old-") || id === "yizhong-bridge";
    await page.goto((old ? "/old/" : "/") + "tour/#landmark=" + id);
    await page
      .locator('.viewer-body[data-view="' + id + '"][data-detail-status=ready]')
      .waitFor();
    await page.addStyleTag({
      content:
        ".viewer-pins,.tour-overlay,.viewer-controls,.viewer-stage button {visibility:hidden!important}",
    });
    const image = await page
      .locator(".viewer-stage canvas")
      .screenshot({ animations: "disabled" });
    await sharp(image)
      .resize(1200, 630)
      .webp({ quality: 88 })
      .toFile("src/content/photos/" + id + ".webp");
  }
} finally {
  await browser.close();
  server.close();
}
