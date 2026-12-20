import assert from "node:assert/strict";
import { chromium } from "playwright";
import { serve } from "./static-server.mjs";

const poster = "guiyang-yizhong.webp";
const overview = ["guiyang-yizhong.glb", poster];

async function check(browser, baseURL, name, options, run) {
  const context = await browser.newContext({ baseURL, ...options });
  console.log("Testing", name);
  try {
    const page = await context.newPage();
    const errors = [];
    const requests = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      const { pathname } = new URL(request.url());
      if (pathname.startsWith("/campus-preview/")) requests.push(pathname.split("/").pop());
    });
    const expectAssets = (...files) =>
      assert.deepEqual([...requests].sort(), files.sort(), name + " campus requests");
    await run(page, expectAssets);
    assert.deepEqual(errors, [], name + " uncaught exceptions");
    console.log("Passed", name);
  } finally {
    await context.close();
  }
}

function tour({ path, launch, area, first, nearby, model, touch = false, retry = false }) {
  return async (page, expectAssets) => {
    const activate = (locator) => touch ? locator.tap() : locator.click();
    const viewer = page.locator("main.tour");
    const button = (selector) => activate(viewer.locator("button" + selector));
    const at = async (view, detail = "idle") => {
      await viewer.locator(
        `.viewer-body[data-status="ready"][data-view="${view}"][data-detail-status="${detail}"] .viewer-stage:not([data-moving])`,
      ).waitFor();
    };

    await page.goto(path);
    const trigger = page.getByRole("link", { name: launch });
    await trigger.waitFor();
    expectAssets();
    if (touch) await activate(trigger);
    else await trigger.press("Enter");
    await page.waitForURL(path + "tour/");
    await page.locator('nav [aria-current="page"][href="' + path + 'tour/"]').waitFor();
    await at("overview");
    await viewer.locator("canvas").waitFor();
    assert.equal(await viewer.locator("button[data-pin]:visible").count(), 5);
    expectAssets(...overview);

    await button(`[data-pin="${area}"]`);
    await at("area-" + area);
    expectAssets(...overview);
    if (retry) {
      // A damaged detail must leave the overview usable and allow a fresh download.
      await page.route("**/campus-preview/" + model, (route) =>
        route.fulfill({ contentType: "model/gltf-binary", body: "glTF" }), { times: 1 });
    }
    await button(`[data-landmark="${first}"]`);
    if (retry) {
      await at(first, "failed");
      expectAssets(...overview, model);
      await button(".viewer-retry");
    }
    await at(first, "ready");
    await button(`[data-landmark="${nearby}"]`);
    await at(nearby, "ready");
    await button('[data-back="area"]');
    await at("area-" + area);
    await button('[data-back="overview"]');
    await at("overview");
    expectAssets(...overview, model, ...(retry ? [model] : []));

    if (touch) await activate(page.locator('header nav a[href="/"]'));
    else await page.goBack();
    await page.waitForURL(path);
    await trigger.waitFor();
  };
}

async function unsupported(page, expectAssets) {
  // Only simulate the absence of 3D. The normal tour always uses browser defaults.
  await page.addInitScript(() => {
    if (sessionStorage.getItem("restore-graphics")) return;
    Object.defineProperty(navigator, "gpu", { value: undefined });
    const getContext = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, ...args) {
      return type === "webgl2" ? null : getContext.call(this, type, ...args);
    };
  });
  const link = (name) => page.getByRole("link", { name, exact: true });
  const help = async (path, heading) => {
    await page.waitForURL(path + "unsupported/");
    await page.getByRole("heading", { name: heading }).waitFor();
    assert.equal(await page.locator(".viewer-trigger").count(), 0);
    expectAssets();
  };
  await page.goto("/");
  await page.locator(".viewer-trigger").waitFor();
  expectAssets();
  await page.goto("/tour/", { waitUntil: "commit" });
  await help("/", "当前浏览器无法开启 3D 导览");
  await link("English").click();
  await help("/en/", "3D is unavailable in this browser");
  await page.goto("/en/tour/", { waitUntil: "commit" });
  await help("/en/", "3D is unavailable in this browser");
  await page.evaluate(() => sessionStorage.setItem("restore-graphics", "1"));
  await link("Check again").click();
  await page.waitForURL("/en/tour/");
  await page.locator('[data-status="ready"] canvas').waitFor();
  expectAssets(...overview);
}

async function staticImage(page, expectAssets) {
  await page.addInitScript(() => { window.ResizeObserver = undefined; });
  await page.goto("/tour/", { waitUntil: "commit" });
  await page.waitForURL("/unsupported/");
  const image = page.getByRole("link", { name: "查看静态全景" });
  await image.waitFor();
  expectAssets();
  await image.click();
  await page.waitForURL("/campus-preview/" + poster);
  await page.waitForFunction(() => document.images[0]?.naturalWidth > 0);
  expectAssets(poster);
}

async function overviewFailure(page, expectAssets) {
  await page.route("**/campus-preview/" + overview[0], (route) => route.abort());
  await page.goto("/tour/");
  await page.locator('.viewer-body[data-status="failed"]').waitFor();
  await page.waitForFunction(() => document.querySelector(".viewer-poster").naturalWidth > 0);
  assert.equal(await page.locator(".viewer-stage canvas").count(), 0);
  expectAssets(...overview);
}

async function revisit(page, expectAssets) {
  const plaza = "guiyang-plaza.glb";
  const courts = "guiyang-courts.glb";
  const visit = async (id, state = "ready") => {
    await page.locator(`button[data-landmark="${id}"]`).click();
    await page.locator(`[data-view="${id}"][data-detail-status="${state}"]`).waitFor();
  };
  const study = () => page.locator("button[data-pin=study]").click();
  await page.goto("/tour/");
  await study();
  await visit("entrance");

  // Keep the first courts response pending, then leave before it arrives.
  const match = "**/campus-preview/" + courts;
  const blocked = Promise.withResolvers();
  await page.route(match, blocked.resolve, { times: 1 });
  await visit("dezhong", "loading");
  const route = await blocked.promise;
  await page.locator("[data-back=area]").click();
  await route.continue();
  await visit("entrance");
  expectAssets(...overview, plaza, courts);

  // The cancelled model must still download. Once both are decoded, crossing
  // the boundary in either direction should no longer need the network.
  await visit("dezhong");
  await visit("entrance");
  await visit("dezhong");
  expectAssets(...overview, plaza, courts, courts);
  await page.locator(".viewer-stage").press("Home");
  await study();
  await visit("entrance");
  expectAssets(...overview, plaza, courts, courts, plaza);
}

async function navigation(page) {
  const scheme = () => page.evaluate(() => getComputedStyle(document.documentElement).colorScheme);
  await page.goto("/");
  assert.equal(await scheme(), "dark");
  await page.getByRole("button", { name: "切换浅色模式" }).click();
  assert.equal(await scheme(), "light");
  await page.goto("/tour/");
  const canvas = page.locator('[data-status="ready"] canvas');
  await canvas.waitFor();
  assert.equal(await scheme(), "light");
  await page.getByRole("button", { name: "切换深色模式" }).click();
  await page.reload();
  await canvas.waitFor();
  assert.equal(await scheme(), "dark");
  await page.getByRole("link", { name: "English" }).click();
  await page.waitForURL("/en/tour/");
  await canvas.waitFor();
  for (const [width, height] of [[320, 640], [740, 360]]) {
    await page.setViewportSize({ width, height });
    await page.waitForFunction(() => document.documentElement.scrollWidth <= innerWidth);
    const box = await canvas.boundingBox();
    assert.ok(box.width > 180 && box.height > 100 && box.y + box.height <= height);
  }
}

const { server, base } = await serve();
try {
  const browser = await chromium.launch();
  try {
    await check(browser, base, "theme and direct navigation", { colorScheme: "dark" }, navigation);
    await check(browser, base, "unsupported browser and retry", {}, unsupported);
    await check(browser, base, "missing browser API and static panorama", {}, staticImage);
    await check(browser, base, "early overview failure", {}, overviewFailure);
    await check(browser, base, "cancel, revisit and reset", { reducedMotion: "reduce" }, revisit);
    await check(browser, base, "desktop tour and detail retry", {
      viewport: { width: 1280, height: 800 },
    }, tour({
      path: "/en/", launch: "Explore in 3D", area: "intl", first: "international",
      nearby: "international-dining", model: "guiyang-courts.glb", retry: true,
    }));
    await check(browser, base, "mobile touch tour", {
      viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true,
      reducedMotion: "reduce",
    }, tour({
      path: "/", launch: "进入 3D 导览", area: "study", first: "entrance",
      nearby: "admin", model: "guiyang-plaza.glb", touch: true,
    }));
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
