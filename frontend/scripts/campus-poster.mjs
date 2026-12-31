// Run from frontend/ after regenerating the campus GLBs. Reuse the site's
// camera, lighting, decoder and renderer without running a dev server.
import { chromium } from "playwright";
import { writeFile } from "node:fs/promises";
import budgets from "../tests/model-budgets.json" with { type: "json" };

function posterBudget(prefix) {
  const dir = "public/campus-preview";
  let remaining = budgets.campusBytes;
  for (const { name } of Deno.readDirSync(dir)) {
    if (name.startsWith(prefix + "-") && name.endsWith(".glb")) {
      remaining -= Deno.statSync(dir + "/" + name).size;
    }
  }
  return remaining;
}

const { outputFiles } = await Deno.bundle({
  entrypoints: ["src/scenes/graphics.ts"],
  platform: "browser",
  write: false,
});
const runtime = outputFiles[0].text();
const browser = await chromium.launch({ args: ["--disable-webgpu"] });
try {
  const page = await browser.newPage({
    viewport: { width: 1200, height: 800 },
  });
  await page.route("**/*", (route) => {
    switch (new URL(route.request().url()).pathname) {
      case "/":
        return route.fulfill({
          contentType: "text/html",
          body:
            "<!doctype html><style>body{margin:0}canvas{width:100vw;height:100vh}</style><body>",
        });
      case "/graphics.js":
        return route.fulfill({ contentType: "text/javascript", body: runtime });
      case "/guiyang-yizhong.glb":
      case "/xingtan-yizhong.glb":
        return route.fulfill({
          path: "public/campus-preview" +
            new URL(route.request().url()).pathname,
        });
      default:
        return route.abort();
    }
  });
  for (const prefix of ["guiyang", "xingtan"]) {
    await page.goto("http://localhost/");
    const data = await page.evaluate(async ({ prefix, remaining }) => {
      const { openCampusViewer } = await import("/graphics.js");
      const noop = () => {};
      const viewer = await openCampusViewer(
        document.body,
        `/${prefix}-yizhong.glb`,
        new AbortController().signal,
        noop,
        noop,
        noop,
        noop,
        [],
        prefix,
      );
      try {
        const canvas = document.querySelector("canvas");
        for (let quality = 0.95; quality >= 0.3; quality -= 0.04) {
          const url = canvas.toDataURL("image/webp", quality);
          if (!url.startsWith("data:image/webp;base64,")) break;
          const payload = url.split(",")[1];
          const bytes = atob(payload).length;
          if (bytes < 10000) {
            throw new Error("Unexpectedly small campus render");
          }
          if (bytes <= remaining) return payload;
        }
        throw new Error("Unable to encode a WebP within the poster budget");
      } finally {
        await viewer.dispose();
      }
    }, { prefix, remaining: posterBudget(prefix) });
    const webp = Buffer.from(data, "base64");
    await writeFile(`public/campus-preview/${prefix}-yizhong.webp`, webp);
    console.log(`Saved a 1200 × 800 ${prefix} poster (${webp.length} bytes).`);
  }
} finally {
  await browser.close();
}
