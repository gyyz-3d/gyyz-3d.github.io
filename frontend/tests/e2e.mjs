import { checkAnalytics } from "./analytics-browser.mjs";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { verifyWechatQr } from "../scripts/verify-wechat-qr.mjs";
import { serve } from "./static-server.mjs";

const poster = "guiyang-yizhong.webp";
const overview = ["guiyang-yizhong.glb", poster];
const oldPoster = "xingtan-yizhong.webp";
const oldOverview = ["xingtan-yizhong.glb", oldPoster];

async function check(browser, baseURL, name, options, run) {
  const context = await browser.newContext({
    baseURL,
    storageState: {
      cookies: [],
      origins: [
        {
          origin: new URL(baseURL).origin,
          localStorage: [{ name: "campus-statistics", value: "no" }],
        },
      ],
    },
    ...options,
  });
  console.log("Testing", name);
  try {
    const page = await context.newPage();
    const errors = [];
    const requests = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      const { pathname } = new URL(request.url());
      if (pathname.startsWith("/campus-preview/"))
        requests.push(pathname.split("/").pop());
    });
    const expectAssets = (...files) =>
      assert.deepEqual(
        [...requests].sort(),
        files.sort(),
        name + " campus requests",
      );
    await run(page, expectAssets);
    assert.deepEqual(errors, [], name + " uncaught exceptions");
    console.log("Passed", name);
  } finally {
    await context.close();
  }
}

function tour({
  path,
  launch,
  area,
  first,
  nearby,
  model,
  touch = false,
  retry = false,
}) {
  return async (page, expectAssets) => {
    const activate = (locator) => (touch ? locator.tap() : locator.click());
    const viewer = page.locator("main.tour");
    const button = (selector) => activate(viewer.locator("button" + selector));
    const at = async (view, detail = "idle") => {
      await viewer
        .locator(
          `.viewer-body[data-status="ready"][data-view="${view}"][data-detail-status="${detail}"] .viewer-stage:not([data-moving])`,
        )
        .waitFor();
    };

    await page.goto(path);
    const trigger = page.getByRole("link", { name: launch });
    await trigger.waitFor();
    expectAssets();
    if (touch) await activate(trigger);
    else await trigger.press("Enter");
    await page.waitForURL(path + "tour/");
    await page
      .locator(
        '.tour-menu[data-active] [aria-current="page"][href="' +
          path +
          'tour/"]',
      )
      .waitFor({ state: "attached" });
    await at("overview");
    await viewer.locator("canvas").waitFor();
    assert.equal(await viewer.locator("button[data-pin]:visible").count(), 5);
    expectAssets(...overview);

    await button(`[data-pin="${area}"]`);
    await at("area-" + area);
    expectAssets(...overview);
    if (retry) {
      // A damaged detail must leave the overview usable and allow a fresh download.
      await page.route(
        "**/campus-preview/" + model,
        (route) =>
          route.fulfill({ contentType: "model/gltf-binary", body: "glTF" }),
        { times: 1 },
      );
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
    if (nearby === "admin") {
      assert.equal(await viewer.locator("[data-closeup]").count(), 0);
    }
    await button('[data-back="area"]');
    await at("area-" + area);
    await button('[data-back="overview"]');
    await at("overview");
    expectAssets(...overview, model, ...(retry ? [model] : []));

    if (touch) await activate(page.locator('header nav a[href="/"]'));
    else {
      await page.goBack();
      await at("area-" + area);
      await page.goForward();
      await at("overview");
      await page.locator('header nav a[href="/en/"]').click();
    }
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
  await page.addInitScript(() => {
    window.ResizeObserver = undefined;
  });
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

async function oldCampusFallback(page, expectAssets) {
  await page.addInitScript(() => {
    window.ResizeObserver = undefined;
  });
  await page.goto("/old/tour/", { waitUntil: "commit" });
  await page.waitForURL("/old/unsupported/");
  await page.click("a.language");
  await page.waitForURL("/en/old/unsupported/");
  assert.equal(
    await page.getByRole("link", { name: "Check again" }).getAttribute("href"),
    "/en/old/tour/",
  );
  expectAssets();
  await page.getByRole("link", { name: "View campus image" }).click();
  await page.waitForURL("/campus-preview/" + oldPoster);
  await page.waitForFunction(() => document.images[0]?.naturalWidth > 0);
  expectAssets(oldPoster);
}

async function oldCampusTour(page, expectAssets) {
  const at = (id, detail = "idle") =>
    page
      .locator(
        `[data-status=ready][data-view="${id}"][data-detail-status="${detail}"] canvas`,
      )
      .waitFor();
  const river = "xingtan-river.glb";
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "share", {
      value: async ({ url }) => {
        window.shared = url;
      },
    });
  });
  await page.goto("/");
  const menuPosition = await page.locator(".tour-menu summary").boundingBox();
  await page.tap('.campus-choice a[href="/old/"]');
  await page.waitForURL("/old/");
  await page
    .locator(".reconstruction-note")
    .filter({ hasText: /2005/ })
    .waitFor();
  await page.tap("a.language");
  await page.waitForURL("/en/old/");
  await page
    .locator('.campus-choice [aria-current=page][href="/en/old/"]')
    .waitFor();
  expectAssets();
  await page.tap(".viewer-trigger");
  await page.waitForURL("/en/old/tour/");
  await at("overview");
  await page.locator("[data-pin=river]").waitFor();
  assert.equal(await page.locator("button[data-pin]:visible").count(), 4);
  assert.equal(await page.locator("button[data-landmark]:visible").count(), 0);
  await page.tap("[data-pin=river]");
  await at("area-river");
  await page.tap("[data-tour-search]");
  const search = page.getByRole("combobox");
  await search.fill("一中桥");
  await page.locator("[data-result=yizhong-bridge]").waitFor();
  expectAssets(...oldOverview);
  await search.press("Enter");
  await at("yizhong-bridge", "ready");
  await page.tap("[data-tour-share]");
  assert.equal(await page.evaluate(() => window.shared), page.url());
  expectAssets(...oldOverview, river);
  await page.tap("a.language");
  await page.waitForURL("/old/tour/#landmark=yizhong-bridge");
  await at("yizhong-bridge", "ready");
  await page.tap("[data-back=area]");
  await page.tap("[data-landmark=old-gate]");
  await at("old-gate", "ready");
  await page.waitForURL("/old/tour/#landmark=old-gate");
  const gateUrl = page.url();
  await page.tap("[data-closeup=false]");
  await page.locator("[data-closeup=true]").waitFor();
  await page.locator(".viewer-stage[data-perspective]").waitFor();
  assert.equal(page.url(), gateUrl);
  await page.tap("[data-yard=false]");
  await page.locator("[data-closeup=false]").waitFor();
  await page.locator("[data-yard=true]").waitFor();
  assert.equal(page.url(), gateUrl);
  await page.tap("[data-yard=true]");
  await page.locator("[data-yard=false]").waitFor();
  await page.locator(".viewer-stage[data-perspective]").waitFor();
  assert.equal(page.url(), gateUrl);
  expectAssets(...oldOverview, river, ...oldOverview, river);
  assert.deepEqual(
    await page.locator(".tour-menu summary").boundingBox(),
    menuPosition,
  );
  await page.tap(".tour-menu summary");
  await page.tap('header nav a[href="/tour/"]');
  await page.waitForURL("/tour/");
  await at("overview");
  await page.locator("[data-pin=study]").waitFor();
  expectAssets(...oldOverview, river, ...oldOverview, river, ...overview);
}

async function overviewFailure(page, expectAssets) {
  await page.route("**/campus-preview/" + overview[0], (route) =>
    route.abort(),
  );
  await page.goto("/tour/");
  await page.locator('.viewer-body[data-status="failed"]').waitFor();
  await page.waitForFunction(
    () => document.querySelector(".viewer-poster").naturalWidth > 0,
  );
  assert.equal(await page.locator(".viewer-stage canvas").count(), 0);
  expectAssets(...overview);
}

async function lakeside(page, expectAssets) {
  await page.goto("/tour/#landmark=lake");
  await page.getByRole("button", { name: "近看湖岸" }).click();
  await page
    .locator('[data-view="lake"] .viewer-stage[data-perspective]')
    .waitFor();
  await page.locator("[data-closeup=true]").click();
  await page
    .locator('[data-view="lake"] .viewer-stage:not([data-perspective])')
    .waitFor();
  assert.equal(new URL(page.url()).hash, "#landmark=lake");
  await page.click("[data-landmark=faculty-residence]");
  await page.waitForURL("/tour/#landmark=faculty-residence");
  await page.click("[data-landmark=residences]");
  await page
    .locator(
      "[data-view=residences] [data-landmark=faculty-residence]:not([data-arrow])",
    )
    .waitFor();
  expectAssets(...overview, "guiyang-hill.glb");
}

async function revisit(page, expectAssets) {
  const plaza = "guiyang-plaza.glb";
  const courts = "guiyang-courts.glb";
  const visit = async (id, state = "ready") => {
    await page.locator(`button[data-landmark="${id}"]`).click();
    await page
      .locator(`[data-view="${id}"][data-detail-status="${state}"]`)
      .waitFor();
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

async function markerToggle(page, expectAssets) {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "share", { value: async () => {} });
  });
  const toggle = page.getByRole("button", { name: "显示地图标记" });
  const layer = page.locator(".viewer-pins");
  const pins = page.locator(".viewer-pin:visible");
  const hidden = async () => {
    await layer.waitFor({ state: "hidden" });
    assert.equal(await pins.count(), 0);
    assert.equal(await layer.getByRole("button").count(), 0);
  };
  await page.goto("/tour/#landmark=history");
  await page
    .locator("[data-detail-status=ready] [data-landmark=mofan][data-arrow]")
    .waitFor();
  assert.equal(await toggle.getAttribute("aria-pressed"), "true");
  const url = page.url();
  const entries = await page.evaluate(() => history.length);
  await toggle.press("Space");
  await hidden();
  assert.equal(await toggle.getAttribute("aria-pressed"), "false");
  assert.ok(
    await toggle.evaluate((button) => document.activeElement === button),
  );
  await page.keyboard.press("Enter");
  await page.locator("[data-landmark=mofan]").waitFor();
  assert.equal(page.url(), url);
  assert.equal(await page.evaluate(() => history.length), entries);
  expectAssets(...overview, "guiyang-sport.glb");

  await toggle.tap();
  await page.tap("[data-tour-search]");
  await page.getByRole("combobox").fill("学生宿舍");
  await page.tap("[data-result=residences]");
  await page
    .locator("[data-view=residences][data-detail-status=ready]")
    .waitFor();
  await hidden();
  await page.reload();
  await toggle.waitFor();
  await hidden();
  await page.tap("a.language");
  await page.waitForURL("/en/tour/#landmark=residences");
  const english = page.getByRole("button", { name: "Show map markers" });
  await english.waitFor();
  await hidden();
  for (const width of [416, 428, 568, 375]) {
    await page.setViewportSize({ width, height: 812 });
    const back = await page.locator("[data-back]").boundingBox();
    const tools = await page.locator(".tour-tools").boundingBox();
    assert.ok(
      back.x + back.width <= tools.x,
      "English tools clear Back at " + width,
    );
  }
  await english.tap();
  await page.locator("[data-landmark=dorm-1]").waitFor();
  assert.equal(await page.locator("[data-dorm]:visible").count(), 9);
  await english.tap();
  const stage = page.locator(".viewer-stage");
  await stage.press("-");
  await stage.press("-");
  await page.locator('[data-view="area-life"]').waitFor();
  await hidden();
  await english.tap();
  await page.locator("[data-landmark=residences]").waitFor();
  assert.equal(await page.locator("[data-dorm]:visible").count(), 0);
}

async function levels(page, expectAssets) {
  const at = async (view, detail = "idle") => {
    await page
      .locator(
        `[data-view="${view}"][data-status=ready][data-detail-status="${detail}"] .viewer-stage:not([data-moving])`,
      )
      .waitFor();
    // Pins are projected on the next paint after the controls have mounted.
    if (view === "area-life")
      await page.locator("[data-landmark=history]").waitFor();
    if (view === "overview") await page.locator("[data-pin=life]").waitFor();
    if (view === "residences")
      await page.locator("[data-landmark=dorm-1]").waitFor();
    if (view === "dorm-1")
      await page.locator("[data-landmark=dorm-1]").waitFor({ state: "hidden" });
  };
  const pins = page.locator("button[data-landmark]:visible");
  const visible = () =>
    pins.evaluateAll((items) =>
      items.map((item) => item.dataset.landmark).sort(),
    );
  const life = [
    "clinic",
    "dining",
    "faculty-residence",
    "history",
    "lake",
    "residences",
    "zhongshan-gate",
  ];
  const wheel = async (selector) => {
    await page.locator(selector).hover();
    await page.mouse.wheel(0, -1250);
  };
  const stage = page.locator(".viewer-stage");
  await page.goto("/tour/");
  await at("overview");
  assert.deepEqual(await visible(), []);
  await wheel("[data-pin=life]");
  await at("area-life");
  assert.deepEqual(await visible(), life);
  expectAssets(...overview);
  await wheel("[data-landmark=residences]");
  await at("residences", "ready");
  assert.equal(await page.locator("[data-dorm]:visible").count(), 9);
  assert.equal(await page.locator("[data-landmark=hall-2]:visible").count(), 0);
  await wheel("[data-landmark=dorm-1]");
  await at("dorm-1", "ready");
  assert.deepEqual(await visible(), []);
  await page.click("[data-back=parent]");
  await at("residences", "ready");
  await page.click("[data-landmark=dorm-1]");
  await at("dorm-1", "ready");
  // Continuous wheel input, even at the lower clamp, must only go back once.
  await page.evaluate(async () => {
    const canvas = document.querySelector("canvas");
    for (let i = 0; i < 12; i++) {
      canvas.dispatchEvent(
        new WheelEvent("wheel", { deltaY: 1200, bubbles: true }),
      );
      await new Promise((resolve) => setTimeout(resolve, 25));
    }
  });
  await at("residences", "ready");
  await stage.press("-");
  await stage.press("-");
  await at("area-life");
  assert.deepEqual(await visible(), life);
  await page.click("[data-landmark=history]");
  await at("history", "ready");
  await page.locator("[data-landmark=mofan]").waitFor();
  assert.equal(await page.locator("[data-dorm]:visible").count(), 0);
  await page.goBack();
  await at("area-life");
  assert.deepEqual(await visible(), life);
  await stage.press("-");
  await stage.press("-");
  await at("overview");
  assert.deepEqual(await visible(), []);
  expectAssets(...overview, "guiyang-hill.glb", "guiyang-sport.glb");
}

async function pinch(page, expectAssets) {
  await page.goto("/en/tour/");
  const pin = page.locator("[data-pin=life]");
  await pin.waitFor();
  const box = await pin.boundingBox();
  const session = await page.context().newCDPSession(page);
  const send = (type, radius) =>
    session.send("Input.dispatchTouchEvent", {
      type,
      touchPoints: radius
        ? [-1, 1].map((side, id) => ({
            // The first finger starts on the pin, the second on the canvas.
            x: box.x + box.width / 2 + 8 + side * radius,
            y: box.y + box.height / 2,
            id,
          }))
        : [],
    });
  await send("touchStart", 22);
  await send("touchMove", 45);
  await send("touchMove", 65);
  await send("touchEnd", 0);
  await page
    .locator('[data-view="area-life"] [data-landmark="residences"]')
    .waitFor();
  assert.equal(await page.locator("[data-dorm]:visible").count(), 0);
  expectAssets(...overview);
}

async function addresses(page, expectAssets) {
  const at = (id, detail = "ready") =>
    page
      .locator(
        `[data-status=ready][data-view="${id}"][data-detail-status="${detail}"]`,
      )
      .waitFor();
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      value: {
        async writeText(url) {
          if (window.rejectCopy) throw new Error("denied");
          window.copied = url;
        },
      },
    });
    if (location.pathname.startsWith("/en/")) {
      Object.defineProperty(navigator, "share", { value: undefined });
      return;
    }
    Object.defineProperty(navigator, "share", {
      value: async ({ url }) => {
        if (window.shareError)
          throw new DOMException("failed", window.shareError);
        window.shared = url;
      },
    });
  });
  await page.goto("/");
  await page.goto("/tour/#landmark=mofan");
  await at("mofan");
  await page.goBack();
  await page.waitForURL("/");
  await page.goto("/tour/#zone=life");
  await at("area-life", "idle");
  for (const [width, height] of [
    [320, 640],
    [375, 812],
    [568, 320],
    [568, 480],
  ]) {
    await page.setViewportSize({ width, height });
    await page.click("[data-tour-search]");
    const panel = await page.locator(".tour-panel").boundingBox();
    const back = await page.locator("[data-back]").boundingBox();
    const tools = await page.locator(".tour-tools").boundingBox();
    assert.ok(
      panel.x >= 0 && panel.x + panel.width <= width,
      "search fits " + width,
    );
    assert.ok(back.x + back.width <= tools.x, "tools clear back " + width);
    await page.keyboard.press("Escape");
  }
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.click("[data-tour-search]");
  const input = page.getByRole("combobox");
  await input.fill("mfm");
  await page.locator('[data-result="mofan"]').waitFor();
  expectAssets(...overview, "guiyang-sport.glb", ...overview);
  await input.press("Enter");
  await at("mofan");
  assert.equal(new URL(page.url()).hash, "#landmark=mofan");
  assert.equal(await page.locator("[data-tour-copy]").count(), 0);
  assert.equal(
    await page.locator("[data-tour-share]").getAttribute("aria-label"),
    "分享当前视角",
  );
  await page.click("[data-tour-share]");
  assert.equal(await page.evaluate(() => window.shared), page.url());
  await page.evaluate(() => {
    window.shareError = "AbortError";
    window.copied = null;
  });
  await page.click("[data-tour-share]");
  assert.equal(await page.evaluate(() => window.copied), null);
  await page.evaluate(() => {
    window.shareError = "NotAllowedError";
  });
  await page.click("[data-tour-share]");
  const manual = page.locator(".tour-tools input[readonly]");
  await manual.waitFor();
  assert.equal(await manual.inputValue(), page.url());
  assert.equal(await page.evaluate(() => window.copied), null);
  await manual.press("Escape");
  await page.goBack();
  await at("area-life", "idle");
  await page.goForward();
  await at("mofan");
  await page.reload();
  await at("mofan");
  await page.locator("a.language").click();
  await page.waitForURL("/en/tour/#landmark=mofan");
  await at("mofan");
  assert.equal(await page.locator("[data-tour-share]").count(), 0);
  assert.equal(
    await page.locator("[data-tour-copy]").getAttribute("aria-label"),
    "Copy link",
  );
  await page.click("[data-tour-copy]");
  assert.equal(await page.evaluate(() => window.copied), page.url());
  assert.equal(
    await page.locator(".tour-feedback").textContent(),
    "Link copied",
  );
  await page.evaluate(() => {
    window.rejectCopy = true;
  });
  await page.click("[data-tour-copy]");
  await manual.waitFor();
  assert.equal(await manual.inputValue(), page.url());
  await manual.press("Escape");
  await page.click("[data-tour-search]");
  await input.fill("校史墙");
  await page.locator('[data-result="history-wall"]').click();
  await at("history-wall");
  await page.goBack();
  await at("mofan");
  await page.click("[data-back=parent]");
  await at("history");
  await page.click("[data-closeup=false]");
  await at("mofan");
  assert.equal(new URL(page.url()).hash, "#landmark=mofan");
  await page.evaluate(() => {
    location.hash = "landmark=missing";
  });
  await at("overview", "idle");
  assert.equal(new URL(page.url()).hash, "");
}

async function homeFooter(page, expectAssets) {
  const address = "xinhuawinshare@foxmail.com";
  // Exercise the clipboard paths without replacing the user's clipboard.
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      value: {
        async writeText(text) {
          if (location.pathname === "/en/")
            throw new Error("Permission denied");
          window.copied = text;
        },
      },
    });
  });
  for (const zh of [true, false]) {
    await page.setViewportSize(
      zh ? { width: 1280, height: 800 } : { width: 320, height: 640 },
    );
    await page.goto(zh ? "/" : "/en/");
    const footer = page.getByRole("contentinfo");
    const email = footer.getByRole("button", {
      name: zh ? "邮箱" : "Email",
      exact: true,
    });
    await email.waitFor();
    const stack = footer.getByRole("navigation", {
      name: zh ? "技术栈" : "Built with",
    });
    await stack.getByText(zh ? "技术栈" : "Built with").waitFor();
    assert.deepEqual(
      await stack
        .getByRole("link")
        .evaluateAll((links) => links.map((a) => a.href)),
      [
        "https://nextjs.org/",
        "https://bun.com/",
        "https://astryx.atmeta.com/",
        "https://threejs.org/",
      ],
    );
    const logos = await stack.boundingBox();
    const github = page.getByRole("link", { name: /GitHub/ });
    assert.equal(
      await github.getAttribute("href"),
      "https://github.com/gyyz-3d",
    );
    const notice = footer.getByText(
      zh
        ? "校友开发 · 非贵阳一中官网"
        : "Alumni-built · Not the school’s official website",
    );
    const box = await notice.boundingBox();
    assert.ok(
      box && box.x >= 0 && box.x + box.width <= page.viewportSize().width,
    );
    assert.ok(
      zh ? box.x + box.width <= logos.x : box.y >= logos.y + logos.height,
    );
    const contact = await footer.locator(".footer-contact").boundingBox();
    assert.ok(
      contact.x + contact.width < logos.x &&
        logos.x + logos.width <= page.viewportSize().width,
    );
    await email.click();
    const dialog = page.getByRole("dialog");
    assert.equal(
      await dialog.getByRole("link").getAttribute("href"),
      "mailto:" + address,
    );
    const copy = dialog.getByRole("button", {
      name: zh ? "复制邮箱" : "Copy email",
    });
    const addressBox = await dialog.getByText(address).boundingBox();
    const copyBox = await copy.boundingBox();
    assert.ok(addressBox.x + addressBox.width <= copyBox.x);
    assert.ok(
      Math.abs(
        addressBox.y + addressBox.height / 2 - copyBox.y - copyBox.height / 2,
      ) < 2,
    );
    await copy.click();
    const feedback = dialog
      .getByRole("status")
      .filter({ hasText: zh ? /已复制/ : /manually/ });
    await feedback.waitFor();
    if (zh) assert.equal(await page.evaluate(() => window.copied), address);
    await page.keyboard.press("Escape");
    await email.click();
    await dialog.waitFor();
    assert.equal(await feedback.count(), 0);
    await page.keyboard.press("Escape");
    await footer
      .getByRole("button", { name: zh ? "添加微信" : "Add on WeChat" })
      .click();
    const preview = dialog.getByRole("img");
    await preview.evaluate((image) => image.decode());
    assert.equal(await preview.getAttribute("src"), "/contact/wechat.svg");
    await verifyWechatQr(await preview.screenshot(), "Rendered WeChat popover");
    const href = await dialog.getByRole("link").getAttribute("href");
    assert.equal(href, "/contact/wechat.png");
    await verifyWechatQr(
      await (await page.request.get(href)).body(),
      "Exported PNG",
    );
    await page.keyboard.press("Escape");
    expectAssets();
  }
}

async function campusSwitch(page, expectAssets) {
  const layout = () =>
    page
      .locator(
        "header, .campus-choice, h1, .viewer-trigger, .campus-art, footer",
      )
      .evaluateAll((elements) =>
        elements.map((element) => element.getBoundingClientRect().toJSON()),
      );
  const menu = page.locator(".tour-menu");
  const trigger = menu.locator("summary");
  const links = menu.locator("a");
  const selected = (path) =>
    page
      .locator(`.campus-choice [aria-current=page][href="${path}"]`)
      .waitFor();
  for (const [path, width, height] of [
    ["/", 1440, 900],
    ["/en/", 320, 640],
  ]) {
    await page.setViewportSize({ width, height });
    await page.goto(path);
    await page.evaluate(async () => {
      await document.fonts.ready;
      window.artTransitions = [];
      document
        .querySelector(".campus-art")
        .addEventListener("transitionrun", (event) => {
          if (event.propertyName === "opacity")
            window.artTransitions.push(event.pseudoElement);
        });
    });
    const initial = await layout();
    const origin = await page.evaluate(() => performance.timeOrigin);
    const old = path + "old/";
    await page.click(`.campus-choice [href="${old}"]`);
    await selected(old);
    assert.equal(await page.evaluate(() => performance.timeOrigin), origin);
    assert.deepEqual(await layout(), initial);
    assert.equal(
      await page.getAttribute(".viewer-trigger", "href"),
      old + "tour/",
    );
    assert.equal(await page.getAttribute("header nav > a", "href"), old);
    assert.equal(
      await page.getAttribute(".language", "href"),
      path === "/" ? "/en/old/" : "/old/",
    );
    await page.waitForFunction(() => /杏坛巷|Xingtan/.test(document.title));
    await page.waitForFunction(() =>
      ["::before", "::after"].every((layer) =>
        window.artTransitions.includes(layer),
      ),
    );
    await page.waitForFunction(
      (path) =>
        document.querySelector("link[rel=canonical]").href ===
        "https://gyyz-3d.github.io" + path,
      old,
    );
    assert.equal(
      await page.locator('meta[property="og:url"]').getAttribute("content"),
      "https://gyyz-3d.github.io" + old,
    );
    assert.equal(
      await page.locator(".tour-directory").getAttribute("href"),
      old + "guides/",
    );
    assert.equal(await page.locator(".discovery,.privacy-switch").count(), 0);
    assert.equal(
      await page.evaluate(
        () =>
          JSON.parse(
            document.querySelector('script[type="application/ld+json"]')
              .textContent,
          ).url,
      ),
      "https://gyyz-3d.github.io" + old,
    );
    await page.click(".campus-choice [aria-current]");
    await page.goBack();
    await selected(path);
    await page.goForward();
    await selected(old);
    await page.reload();
    await selected(old);
    await trigger.hover();
    await links.first().waitFor();
    assert.equal(
      await menu.locator("[aria-current]").getAttribute("href"),
      old + "tour/",
    );
    assert.equal(await links.first().getAttribute("href"), path + "tour/");
    const box = await menu.locator(".tour-links").boundingBox();
    assert.ok(box.x >= 0 && box.x + box.width <= width);
    assert.ok(
      await page.evaluate(
        () => document.querySelector("header").scrollWidth <= innerWidth,
      ),
    );
    await page.mouse.move(3, height - 5);
    await page.locator(".tour-menu[open]").waitFor({ state: "detached" });
    await trigger.click();
    await links.first().waitFor();
    await trigger.click();
    assert.equal(await menu.getAttribute("open"), null);
    await trigger.press("ArrowDown");
    assert.ok(
      await links.first().evaluate((link) => link === document.activeElement),
    );
    await page.keyboard.press("Tab");
    assert.ok(
      await links.nth(1).evaluate((link) => link === document.activeElement),
    );
    await page.keyboard.press("Tab");
    assert.ok(
      await links.last().evaluate((link) => link === document.activeElement),
    );
    await page.keyboard.press("Escape");
    assert.ok(
      await trigger.evaluate((element) => element === document.activeElement),
    );
    await trigger.press("Enter");
    await page.locator(".tour-menu[open]").waitFor();
    await page.mouse.click(3, height - 5);
    assert.equal(await menu.getAttribute("open"), null);
    expectAssets();
  }
}

async function guides(page, expectAssets) {
  for (const width of [320, 390, 768, 1440]) {
    await page.setViewportSize({ width, height: 800 });
    await page.goto(width === 320 ? "/en/" : "/");
    await page.click(".tour-menu summary");
    await page.click(".tour-directory");
    await page.locator(".directory h1").waitFor();
    await page.click(".directory-switch");
    await page.locator(".stories a").first().waitFor();
    assert.equal(await page.locator(".directory > details").count(), 4);
    await page.click(".directory-switch");
    await page.locator(".stories a").first().scrollIntoViewIfNeeded();
    assert.equal(
      await page.locator(".discovery .reading > details").count(),
      5,
    );
    await page.locator(".directory > details > summary").first().click();
    assert.ok(
      await page.locator('.discovery a[href$="#landmark=lake"]').isVisible(),
    );
    await page.locator(".stories a").first().click();
    await page.locator(".essay h1").waitFor();
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    );
    assert.equal(await page.locator(".stop").count(), 4);
    await page.click("a.language");
    await page.locator(".essay h1").waitFor();
    assert.equal(
      new URL(page.url()).pathname,
      (width === 320 ? "/" : "/en/") + "guides/nanming-lake/",
    );
    expectAssets();
  }
  const response = await page.goto("/guides/not-a-guide/");
  assert.equal(response.status(), 404);
}

async function firstVisit(page, expectAssets) {
  const notice = page.locator(".privacy-notice");
  const enabled = page.locator('.privacy-switch[aria-checked="true"]');
  const disabled = page.locator(
    '.privacy-switch[aria-checked="false"]:enabled',
  );
  await page.goto("/privacy/");
  if (!(await page.locator(".privacy-switch").count())) {
    await page.locator(".choice-status").waitFor();
    assert.equal(await notice.count(), 0);
    return;
  }
  await notice.getByText("访问统计已开启").waitFor();
  await enabled.waitFor();
  assert.ok(await notice.evaluate((n) => !n.contains(document.activeElement)));
  await notice.getByText("保持开启").click();
  await notice.waitFor({ state: "hidden" });
  await page.goto("/en/privacy/");
  await enabled.waitFor();
  assert.equal(await notice.count(), 0);
  await enabled.click();
  await disabled.waitFor();
  await page.reload();
  await disabled.waitFor();
  assert.equal(await notice.count(), 0);

  await page.evaluate(() => localStorage.clear());
  await page.goto("/en/old/");
  await notice.getByText("Analytics is on").waitFor();
  assert.ok(
    await notice.evaluate(
      (d) => d.scrollWidth <= d.clientWidth && d.scrollHeight <= d.clientHeight,
    ),
  );
  const mobile = await notice.boundingBox();
  assert.ok(Math.abs(mobile.x + mobile.width / 2 - 160) <= 1);
  assert.ok(mobile.y > 284);
  await notice.getByText("Turn off").click();
  await page.goto("/privacy/");
  await disabled.waitFor();
  assert.equal(await notice.count(), 0);

  await page.evaluate(() => localStorage.clear());
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await notice.waitFor();
  const desktop = await notice.boundingBox();
  assert.ok(desktop.x > 1000 && desktop.y > 540);
  await page.locator(".campus-choice a").last().click();
  await page.waitForURL("**/old/");
  await notice.waitFor({ state: "hidden" });
  assert.equal(
    await page.evaluate(() => localStorage.getItem("campus-statistics")),
    "seen",
  );
  await page.evaluate(() => localStorage.clear());
  await page.goto("/");
  await notice.waitFor();
  await page.keyboard.press("Escape");
  await notice.waitFor({ state: "hidden" });
  await page.goto("/privacy/");
  await enabled.waitFor();
  assert.equal(await notice.count(), 0);
  await page.evaluate(() => localStorage.clear());
  await page.addInitScript(() =>
    Object.defineProperty(navigator, "doNotTrack", { value: "1" }),
  );
  await page.reload();
  await page.locator(".choice-reason").waitFor();
  assert.equal(await notice.count(), 0);
  assert.equal(await page.locator("#campus-analytics").count(), 0);
  expectAssets();
}

async function privacy(page, expectAssets) {
  const requests = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (
      url.hostname === "cloud.umami.is" ||
      url.pathname.startsWith("/guide-images/")
    )
      requests.push(url.pathname);
  });
  for (const [home, width, height] of [
    ["/", 1440, 900],
    ["/old/", 390, 844],
    ["/en/", 320, 640],
    ["/en/old/", 1024, 768],
  ]) {
    await page.setViewportSize({ width, height });
    await page.goto(home);
    await page.evaluate(() => document.fonts.ready);
    assert.ok(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          document.documentElement.scrollHeight <= innerHeight + 1,
      ),
      home,
    );
    assert.equal(
      await page.locator(".stories, .privacy-switch,.directory").count(),
      0,
    );
    await page.click(".site-notice a");
    await page.waitForURL(
      home.startsWith("/en/") ? "/en/privacy/" : "/privacy/",
    );
    assert.equal(
      await page.locator(".privacy-content details[open]").count(),
      0,
    );
    await page.click(".privacy-content summary");
    await page.locator(".privacy-content details[open]").waitFor();
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  const toggle = page.getByRole("switch");
  if (await toggle.count()) {
    await page.waitForSelector(".privacy-switch:enabled");
    assert.equal(await toggle.getAttribute("aria-checked"), "false");
    await toggle.press("Space");
    await page.locator('.privacy-switch[aria-checked="true"]').waitFor();
    await page.click(".language");
    await page.locator('.privacy-switch[aria-checked="true"]').waitFor();
    await toggle.click();
    await page.reload();
    await page.waitForSelector(".privacy-switch:enabled");
    assert.equal(await toggle.getAttribute("aria-checked"), "false");
    await page.addInitScript(() =>
      Object.defineProperty(navigator, "doNotTrack", { value: "1" }),
    );
    await page.reload();
    await page.waitForSelector(".choice-reason");
    assert.ok(await toggle.isDisabled());
  } else {
    await page.locator(".choice-status").waitFor();
  }
  assert.deepEqual(requests, []);
  expectAssets();
}

async function guideShare(page, expectAssets) {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "share", { value: undefined });
    Object.defineProperty(navigator, "clipboard", {
      value: {
        writeText: async (url) => {
          window.copyResult = url;
        },
      },
    });
  });
  await page.goto("/guides/spring-fruit/?query=private#share");
  await page.locator("#share button").click();
  await page.waitForFunction(() => window.copyResult);
  assert.equal(
    await page.evaluate(() => window.copyResult),
    new URL(page.url()).origin + "/guides/spring-fruit/?via=share",
  );
  const download = page.waitForEvent("download");
  await page.locator("#share a[download]").click();
  assert.equal(
    (await download).suggestedFilename(),
    "zh-spring-fruit-card.jpg",
  );
  expectAssets();
}

async function staticHome(page, expectAssets) {
  await page.goto("/en/");
  await page.click('.campus-choice [href="/en/old/"]');
  await page.waitForURL("/en/old/");
  await page.locator(".reconstruction-note").waitFor();
  await page.click(".tour-menu summary");
  await page.locator('.tour-links [href="/en/old/tour/"]').waitFor();
  expectAssets();
}

async function navigation(page) {
  const scheme = () =>
    page.evaluate(() => getComputedStyle(document.documentElement).colorScheme);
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
  for (const [width, height] of [
    [320, 640],
    [740, 360],
  ]) {
    await page.setViewportSize({ width, height });
    await page.waitForFunction(
      () => document.documentElement.scrollWidth <= innerWidth,
    );
    const box = await canvas.boundingBox();
    assert.ok(
      box.width > 180 && box.height > 100 && box.y + box.height <= height,
    );
  }
}

const { server, base } = await serve();
try {
  const browser = await chromium.launch();
  try {
    await checkAnalytics(browser);
    console.log("Passed analytics defaults, queue and redaction");
    await check(
      browser,
      base,
      "first visit analytics notice",
      {
        viewport: { width: 320, height: 568 },
        storageState: { cookies: [], origins: [] },
      },
      firstVisit,
    );
    await check(
      browser,
      base,
      "single-screen home and optional privacy settings",
      { colorScheme: "dark" },
      privacy,
    );
    await check(
      browser,
      base,
      "topic clipboard fallback and QR download",
      {},
      guideShare,
    );
    await check(
      browser,
      base,
      "static bilingual guides and landmark links",
      { javaScriptEnabled: false },
      guides,
    );
    await check(
      browser,
      base,
      "campus switch, history and tour menu",
      {},
      campusSwitch,
    );
    await check(
      browser,
      base,
      "static campus links without JavaScript",
      { javaScriptEnabled: false },
      staticHome,
    );
    await check(
      browser,
      base,
      "homepage contact and stack links",
      { reducedMotion: "reduce" },
      homeFooter,
    );
    await check(
      browser,
      base,
      "map marker visibility across views and languages",
      {
        viewport: { width: 375, height: 812 },
        hasTouch: true,
        isMobile: true,
        reducedMotion: "reduce",
      },
      markerToggle,
    );
    await check(
      browser,
      base,
      "pinch to open a campus area",
      {
        viewport: { width: 375, height: 812 },
        hasTouch: true,
        isMobile: true,
        reducedMotion: "reduce",
      },
      pinch,
    );
    await check(
      browser,
      base,
      "progressive pins and zoom",
      { reducedMotion: "reduce" },
      levels,
    );
    await check(
      browser,
      base,
      "shared presets and bilingual search",
      { reducedMotion: "reduce" },
      addresses,
    );
    await check(
      browser,
      base,
      "theme and direct navigation",
      { colorScheme: "dark" },
      navigation,
    );
    await check(
      browser,
      base,
      "unsupported browser and retry",
      {},
      unsupported,
    );
    await check(
      browser,
      base,
      "missing browser API and static panorama",
      {},
      staticImage,
    );
    await check(
      browser,
      base,
      "old campus compatibility and poster",
      {},
      oldCampusFallback,
    );
    await check(
      browser,
      base,
      "old campus entry, sharing, search and campus switch",
      {
        viewport: { width: 375, height: 812 },
        isMobile: true,
        hasTouch: true,
        reducedMotion: "reduce",
      },
      oldCampusTour,
    );
    await check(browser, base, "early overview failure", {}, overviewFailure);
    await check(
      browser,
      base,
      "cancel, revisit and reset",
      { reducedMotion: "reduce" },
      revisit,
    );
    await check(
      browser,
      base,
      "lakeside close-up reuses the hill model",
      { reducedMotion: "reduce" },
      lakeside,
    );
    await check(
      browser,
      base,
      "desktop tour and detail retry",
      {
        viewport: { width: 1280, height: 800 },
      },
      tour({
        path: "/en/",
        launch: "Explore in 3D",
        area: "intl",
        first: "international",
        nearby: "international-dining",
        model: "guiyang-courts.glb",
        retry: true,
      }),
    );
    await check(
      browser,
      base,
      "mobile touch tour",
      {
        viewport: { width: 375, height: 812 },
        isMobile: true,
        hasTouch: true,
        reducedMotion: "reduce",
      },
      tour({
        path: "/",
        launch: "进入 3D 导览",
        area: "study",
        first: "entrance",
        nearby: "admin",
        model: "guiyang-plaza.glb",
        touch: true,
      }),
    );
  } finally {
    await browser.close();
  }
} finally {
  server.close();
}
