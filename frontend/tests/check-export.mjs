import assert from "node:assert/strict";
import { readdir } from "node:fs/promises";
import { chromium } from "playwright";
import { serve } from "./static-server.mjs";
import { checkCampusAssets, checkCampusFiles } from "./campus-assets.mjs";
import { checkGuiyangViewer } from "./guiyang-viewer.mjs";

const webgpu = process.env.SITE_TEST_WEBGPU === "1";
const { base, server } = await serve();
try {
  checkCampusFiles(await readdir("out", { recursive: true }));
  await checkCampusAssets(base);
  const browser = await chromium.launch(
    webgpu
      ? {
          executablePath: chromium.executablePath(),
          args: ["--enable-unsafe-webgpu"],
        }
      : { args: ["--disable-webgpu"] },
  );
  try {
    const page = await browser.newPage();
    const requests = [];
    page.on("request", (request) => {
      if (request.url().includes("/campus-preview/"))
        requests.push(request.url());
    });
    await page.goto(base, { waitUntil: "networkidle" });
    await page.getByRole("button", { name: "进入 3D 导览" }).waitFor();
    await page.getByRole("link", { name: "English" }).click();
    await page.getByRole("button", { name: "Explore in 3D" }).waitFor();
    await page.getByRole("link", { name: "简体中文" }).click();
    await page.getByRole("button", { name: "进入 3D 导览" }).waitFor();
    assert.deepEqual(requests, []);
    await page.close();
    await checkGuiyangViewer(browser, base, { webgpu });
    console.log(
      "Verified bilingual static export and 3D tour",
      webgpu ? "WebGPU" : "WebGL2",
    );
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
