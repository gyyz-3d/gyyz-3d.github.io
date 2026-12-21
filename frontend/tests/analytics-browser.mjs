// Exercise the production-only gate without contacting the site or Umami.
import { strict as assert } from "node:assert";
import { origin } from "../src/site-urls";
export async function checkAnalytics(browser) {
  const bundle = await Bun.build({
    entrypoints: ["src/analytics.ts"],
    target: "browser",
    define: {
      "process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID": JSON.stringify("test-site"),
    },
  });
  const page = await browser.newPage();
  try {
    let loads = 0;
    await page.route("**/*", (route) => {
      const url = new URL(route.request().url());
      if (url.origin === origin)
        return route.fulfill({
          contentType: "text/html",
          body: "<html><head></head><body></body></html>",
        });
      if (url.hostname === "cloud.umami.is") {
        loads++;
        return route.fulfill({
          contentType: "application/javascript",
          body: "window.umami={track:hit=>window.hits.push(hit)}",
        });
      }
      return route.abort();
    });
    await page.goto(origin + "/en/old/tour/?secret=test#landmark=old-main");
    const code = await bundle.outputs[0].text();
    await page.evaluate(async (source) => {
      window.hits = [];
      window.metrics = await import(
        URL.createObjectURL(new Blob([source], { type: "text/javascript" }))
      );
      window.metrics.enable();
      window.metrics.track("page_view");
    }, code);
    assert.equal(await page.locator("#campus-analytics").count(), 0);
    await page.evaluate(() => {
      const m = window.metrics;
      localStorage.setItem(m.preference, "yes");
      m.enable();
      m.enable();
      m.track("page_view");
    });
    await page.waitForFunction(() => window.hits.length === 1);
    assert.equal(loads, 1);
    assert.equal(
      await page.locator("#campus-analytics").getAttribute("data-auto-track"),
      "false",
    );
    const hits = await page.evaluate(() => {
      const m = window.metrics;
      m.track("tour_ready");
      localStorage.setItem(m.preference, "no");
      m.track("share_copy");
      return window.hits;
    });
    assert.deepEqual(
      hits.map((h) => h.name),
      [undefined, "tour_ready"],
    );
    for (const hit of hits) {
      assert.equal(hit.url, origin + "/en/old/tour/");
      assert.equal(hit.website, "test-site");
      assert.equal(hit.referrer, "");
      assert.ok(!JSON.stringify(hit).includes("secret"));
    }
  } finally {
    await page.close();
  }
}
