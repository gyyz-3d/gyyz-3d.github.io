import { chromium } from "playwright";
import { resolve } from "node:path";
import assert from "node:assert/strict";
import { serve } from "./static-server.mjs";

const { server, base } = await serve("", resolve(Deno.args[0], "index.html"));
const browser = await chromium.launch({ channel: "chromium" });
try {
  const page = await browser.newPage({
    baseURL: base,
    reducedMotion: "reduce",
  });
  await page.addInitScript(() =>
    localStorage.setItem("campus-statistics", "no")
  );
  const client = await page.context().newCDPSession(page);
  const heap = async () => {
    await client.send("HeapProfiler.collectGarbage");
    return Math.round(
      (await client.send("Runtime.getHeapUsage")).usedSize / 1048576 * 10,
    ) / 10;
  };
  let downloads = 0, requests = 0;
  const models = new Set();
  server.on("request", (req) => {
    if (req.url.startsWith("/game/")) requests++;
    if (req.url.split("?")[0] === "/game/") downloads++;
    if (req.url.endsWith(".glb")) models.add(req.url.split("/").pop());
  });
  const tour = () =>
    page.locator("[data-view=entrance][data-detail-status=ready]").waitFor();
  await page.goto("/tour/#landmark=entrance");
  await tour();
  console.log("tour MiB", await heap());
  for (let i = 0; i < 5; i++) {
    await page.locator(".viewer-game").click();
    if (!i) assert.equal(requests, 0);
    const start = performance.now();
    await page.locator(".game-confirm button").last().click();
    await page.locator("html[data-ready=yes]").waitFor();
    const ms = Math.round(performance.now() - start);
    const gameMiB = await heap();
    await page.locator("#where").click();
    await page.locator(".tour-links a").first().click();
    await tour();
    console.log({
      round: i + 1,
      ms,
      gameMiB,
      tourMiB: await heap(),
      downloads,
    });
  }
  console.log([...models]);
  assert.equal(downloads, 1);
  assert.deepEqual([...models].sort(), [
    "guiyang-plaza.glb",
    "guiyang-yizhong.glb",
  ]);
} finally {
  await browser.close();
  server.close();
}
