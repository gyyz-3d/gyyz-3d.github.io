import assert from "node:assert/strict";

const viewports = [
  { name: "desktop", width: 1280, height: 800 },
  { name: "tablet", width: 768, height: 1024, hasTouch: true },
  { name: "phone", width: 375, height: 812, hasTouch: true, isMobile: true },
];

// Independent of the implementation so moving a stop or changing a pin's
// destination cannot silently change the expected route.
const itinerary = {
  life: ["lake", "residences", "dining", "history"],
  west: ["sport", "west"],
  study: [
    "entrance",
    "admin",
    "dezhong",
    "courts",
    "skybridge",
    "senxun",
    "science",
    "music",
    "academy",
    "library",
  ],
  east: ["east", "basketball", "south-courts"],
  intl: ["international", "international-dining", "international-life"],
};
const areaOf = (id) => Object.keys(itinerary).find((key) => itinerary[key].includes(id));

const still = (page) =>
  page.locator("dialog[open] .viewer-stage:not([data-moving])").waitFor({ timeout: 5000 });
const settle = async (page) => {
  await page.waitForTimeout(250);
  await still(page);
};

async function shot(canvas) {
  // A locator screenshot also captures other layers over the canvas. Keep
  // hover, focus and subpixel text rasterization out of exact model comparisons.
  return (
    await canvas.screenshot({
      style: ".viewer-pins, .viewer-back, .viewer-closeup { visibility: hidden !important; }",
    })
  ).toString("base64");
}

/** Interactive Guiyang viewer dialog: lazy load, controls, light dismiss, focus, no-GPU poster. */
export async function checkGuiyangViewer(browser, base, { path = "/en/", webgpu } = {}) {
  for (const { name, ...options } of viewports) {
    const context = await browser.newContext({ ...options, viewport: options });
    const page = await context.newPage();
    const at = `${name} ${options.width}px`;
    console.log("Testing", at);
    try {
      const errors = [];
      const campusRequests = [];
      page.on("pageerror", (error) => errors.push(error.message));
      page.on("console", (message) => {
        if (message.type() === "error") errors.push(message.text());
      });
      page.on("request", (request) => {
        if (/\/campus-preview\//.test(request.url())) campusRequests.push(request.url());
      });
      await page.goto(`${base}${path}`, { waitUntil: "networkidle" });
      assert.deepEqual(campusRequests, [], `${at}: no campus asset before the dialog opens`);
      const trigger = page.getByRole("button", { name: "Explore in 3D" });
      const dialog = page.locator("dialog.viewer-dialog");
      assert.equal(await dialog.isVisible(), false);
      await trigger.click();
      await dialog.waitFor({ state: "visible" });
      // Astryx Dialog: a native modal <dialog> (it adds aria-modal="true"), named by its title.
      assert.equal(await dialog.getAttribute("role"), null);
      assert.equal(await dialog.getAttribute("aria-modal"), "true");
      const titleId = await dialog.getAttribute("aria-labelledby");
      assert.ok(titleId);
      assert.match(
        await page.locator(`[id="${titleId}"]`).textContent(),
        /^3D VIEWER · GUIYANG NO\.1 HIGH SCHOOL$/,
      );
      assert.equal(await dialog.evaluate((el) => el.matches(":modal")), true);
      assert.ok(
        await dialog.locator(".viewer-close").evaluate((el) => el === document.activeElement),
        `${at}: close button focused on open`,
      );
      const canvas = dialog.locator("canvas");
      await canvas.waitFor({ timeout: 20000 });
      await dialog.locator('.viewer-body[data-status="ready"]').waitFor();
      const backend = await canvas.getAttribute("data-backend");
      assert.ok(webgpu ? backend === "webgpu" : ["webgl", "webgpu"].includes(backend), at);
      assert.ok(
        campusRequests.some((url) => url.endsWith(".glb")),
        `${at}: model fetched on open`,
      );
      await settle(page);

      // A fast backend can render before the dialog finishes scaling in.
      // Measure the actual resting dimensions, including on busy GPU hosts.
      await dialog.evaluate((root) =>
        Promise.allSettled(
          root
            .getAnimations({ subtree: true })
            .filter((animation) => Number.isFinite(animation.effect?.getComputedTiming().endTime))
            .map((animation) => animation.finished),
        ),
      );
      // Every control is at least 44px and nothing overflows horizontally.
      for (const box of await dialog
        .locator("button:visible")
        .evaluateAll((items) => items.map((b) => b.getBoundingClientRect().toJSON()))) {
        assert.ok(box.width >= 44 && box.height >= 44, `${at}: 44px target ${JSON.stringify(box)}`);
      }
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      const frame = await dialog.boundingBox();
      assert.ok(frame.x >= 0 && frame.x + frame.width <= options.width + 0.5, `${at}: dialog fits`);
      if (options.width <= 640) {
        assert.ok(frame.width >= options.width - 1 && frame.height >= options.height - 1, at);
      }

      const initial = await shot(canvas);
      const pin = (id) => dialog.locator(`button[data-pin="${id}"]`);
      const area = (id) => dialog.locator(`button[data-area="${id}"]`);
      const pins = dialog.locator(".viewer-stage button[data-pin]:visible");
      assert.deepEqual(
        await dialog
          .locator("button[data-area]")
          .evaluateAll((items) => items.map((b) => b.dataset.area)),
        Object.keys(itinerary),
      );
      assert.deepEqual(
        await pins.evaluateAll((items) => items.map((b) => b.dataset.pin).sort()),
        Object.keys(itinerary).sort(),
      );
      assert.equal(await dialog.locator(".viewer-tools button").count(), 7);
      const pinPositions = () =>
        pins.evaluateAll((items) =>
          items.map((b) => {
            const { x, y } = b.getBoundingClientRect();
            return [Math.round(x), Math.round(y)];
          }),
        );
      // A projected pin can cover the centre of the canvas, including after a drag.
      const freePoint = () =>
        canvas.evaluate((node) => {
          const r = node.getBoundingClientRect();
          for (const v of [0.5, 0.25, 0.75, 0.1, 0.9]) {
            for (const u of [0.5, 0.25, 0.1]) {
              const x = r.left + u * r.width;
              const y = r.top + v * r.height;
              if (document.elementFromPoint(x, y) === node) return [x, y];
            }
          }
          throw new Error("No unobstructed canvas input target");
        });
      const [cx, cy] = await freePoint();
      const changed = async (label, act) => {
        const before = await shot(canvas);
        await act();
        await settle(page);
        assert.notEqual(await shot(canvas), before, `${at}: ${label} changes the render`);
      };
      const beforeDrag = await pinPositions();
      await changed("pointer drag", async () => {
        await page.mouse.move(cx, cy);
        await page.mouse.down();
        await page.mouse.move(cx + 120, cy + 20, { steps: 8 });
        await page.mouse.up();
      });
      assert.notDeepEqual(await pinPositions(), beforeDrag, `${at}: pins follow the camera`);
      await changed("wheel zoom", async () => {
        await page.mouse.move(...(await freePoint()));
        await page.mouse.wheel(0, -400);
      });
      await dialog.locator(".viewer-stage").focus();
      await changed("ArrowLeft", () => page.keyboard.press("ArrowLeft"));
      await changed("ArrowUp", () => page.keyboard.press("ArrowUp"));
      await changed("+ key", () => page.keyboard.press("+"));
      await changed("zoom out button", () =>
        dialog.getByRole("button", { name: "Zoom out" }).click(),
      );
      await changed("zoom in button", () =>
        dialog.getByRole("button", { name: "Zoom in" }).click(),
      );
      await changed("rotate left button", () =>
        dialog.getByRole("button", { name: "Rotate left" }).click(),
      );
      await changed("rotate right button", () =>
        dialog.getByRole("button", { name: "Rotate right" }).click(),
      );
      await changed("reset button", () =>
        dialog.getByRole("button", { name: "Reset view" }).click(),
      );
      assert.equal(await shot(canvas), initial, `${at}: reset restores the authored view`);
      await page.mouse.move(cx, cy);
      await page.mouse.wheel(0, -300);
      await settle(page);
      await dialog.locator(".viewer-stage").focus();
      await page.keyboard.press("0");
      await settle(page);
      assert.equal(await shot(canvas), initial, `${at}: 0 key resets`);

      const landmark = (id) =>
        dialog.locator(`.viewer-stage button[data-landmark="${id}"]:visible`);
      const back = dialog.locator("button[data-back]");
      assert.equal(await dialog.locator('[data-landmark="overview"]').count(), 0);
      const next = dialog.getByRole("button", { name: "Next stop", exact: true });
      const previous = dialog.getByRole("button", { name: "Previous stop", exact: true });
      const visibleStops = () =>
        dialog
          .locator(".viewer-stage button[data-landmark]:visible")
          .evaluateAll((items) => items.map((b) => b.dataset.landmark).sort());
      const yard = dialog.locator("button[data-yard]");
      const gate = dialog.locator("button[data-gate]");
      const atView = async (id, status) => {
        await dialog
          .locator(`.viewer-body[data-view="${id}"][data-detail-status="${status}"]`)
          .waitFor({ timeout: 15000 });
        await still(page);
        assert.equal(await pins.count(), id === "overview" ? Object.keys(itinerary).length : 0);
        const group = id.startsWith("area-") ? id.slice(5) : areaOf(id);
        if (group) assert.equal(await area(group).getAttribute("aria-current"), "true");
        else assert.equal(await dialog.locator('[data-area][aria-current="true"]').count(), 0);
        assert.equal(
          await back.evaluateAll((buttons) => buttons[0]?.dataset.back ?? null),
          group ? (id.startsWith("area-") ? "overview" : "area") : null,
        );
        const hasYard = status === "ready" && ["dezhong", "courts", "senxun"].includes(id);
        assert.equal(await yard.count(), Number(hasYard), at + " court control at " + id);
        assert.equal(
          await gate.count(),
          Number(status === "ready" && id === "international"),
          at + " entrance control at " + id,
        );
        if (status !== "ready") assert.equal(await dialog.locator(".viewer-closeup").count(), 0);
        if (status === "idle") {
          assert.deepEqual(await visibleStops(), [...(itinerary[group] ?? [])].sort());
        } else {
          assert.ok(await back.isVisible(), `${at}: return to ${group} from ${id}`);
          const links = await visibleStops();
          assert.ok(
            links.length >= 2 && !links.includes(id),
            `${at}: nearby destinations at ${id}`,
          );
          const accessible = await dialog.locator("[data-arrow]:visible").evaluateAll((items) =>
            items.every((button) => {
              const r = button.getBoundingClientRect();
              return (
                r.width >= 44 &&
                r.height >= 44 &&
                button.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2))
              );
            }),
          );
          assert.ok(accessible, `${at}: arrows remain tappable at ${id}`);
        }
      };
      const enterArea = async (group, activate = () => area(group).click()) => {
        const requests = campusRequests.length;
        await activate();
        await atView(`area-${group}`, "idle");
        assert.equal(campusRequests.length, requests, `${at}: no download for area ${group}`);
        assert.equal(await dialog.locator(".viewer-stops").count(), 0);
      };
      const visit = async (id, status = "ready") => {
        const group = areaOf(id);
        if (!(await dialog.locator(`[data-view="area-${group}"]`).count())) {
          if (
            (await back.isVisible()) &&
            (await area(group).getAttribute("aria-current")) === "true"
          ) {
            await enterArea(group, () => back.click());
          } else {
            await enterArea(group);
          }
        }
        await still(page);
        if (options.hasTouch) await landmark(id).tap();
        else await landmark(id).click();
        await atView(id, status);
      };
      const closeup = dialog.locator("button[data-closeup]");
      const checkCloseup = async (id, button = closeup) => {
        const attribute =
          button === yard ? "data-yard" : button === gate ? "data-gate" : "data-closeup";
        const requests = campusRequests.length;
        const original = await shot(canvas);
        const destinations = () =>
          dialog
            .locator("[data-landmark]:visible")
            .evaluateAll((buttons) =>
              buttons.map((button) => [
                button.dataset.landmark,
                button.offsetLeft,
                button.offsetTop,
                button.hasAttribute("data-arrow"),
              ]),
            );
        const initialLinks = await destinations();
        assert.equal(await button.getAttribute(attribute), "false");
        await changed(id + " close-up", () => button.click());
        await atView(id, "ready");
        assert.equal(await button.getAttribute(attribute), "true");
        const secondary = id === "international" ? gate : yard;
        if (await secondary.count()) {
          const [left, right] = await Promise.all([secondary.boundingBox(), closeup.boundingBox()]);
          assert.ok(left.x + left.width + 4 <= right.x, id + " keeps close-up controls apart");
        }
        if (id === "international" || id === "international-dining") {
          const controls = await dialog
            .locator(".viewer-closeup")
            .evaluateAll((items) => items.map((item) => item.getBoundingClientRect().toJSON()));
          for (const pin of await dialog.locator("[data-landmark]:visible").all()) {
            const box = await pin.boundingBox();
            assert.ok(
              controls.every(
                (r) =>
                  box.x + box.width <= r.left ||
                  box.x >= r.right ||
                  box.y + box.height <= r.top ||
                  box.y >= r.bottom,
              ),
              id + " keeps nearby links clear of camera controls",
            );
          }
        }
        await button.click();
        await settle(page);
        assert.equal(await shot(canvas), original, id + " restores the same framing");
        assert.deepEqual(await destinations(), initialLinks, id + " restores dots and arrows");
        assert.equal(campusRequests.length, requests, id + " reframes without downloads");
      };
      const asset = (name) => `${base}/campus-preview/guiyang-${name}`;
      const opening = [asset("yizhong.glb"), asset("yizhong.webp")];
      assert.deepEqual(
        [...new Set(campusRequests)].sort(),
        opening,
        `${at}: only overview and poster before selection`,
      );
      await atView("overview", "idle");
      if (name === "phone") {
        await dialog.locator(".viewer-stage").focus();
        await page.keyboard.press("Tab");
        assert.ok(await pin("life").evaluate((el) => document.activeElement === el));
        for (let i = 0; i < 3; i++) await page.keyboard.press("ArrowLeft");
        for (let i = 0; i < 4; i++) await page.keyboard.press("-");
        await settle(page);
        const reachable = await pins.evaluateAll((buttons) =>
          buttons
            .filter((el) => !el.hidden)
            .every((el) => {
              const r = el.getBoundingClientRect();
              return el.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
            }),
        );
        assert.ok(reachable, "pin captions never intercept another pin");
        await page.keyboard.press("Home");
        await settle(page);
        // A focused dot becomes an edge arrow in place, retaining focus.
        await pin("intl").focus();
        for (let i = 0; i < 9; i++) await page.keyboard.press("+");
        await dialog.locator('[data-pin="intl"][data-arrow]:visible').waitFor();
        assert.ok(await pin("intl").evaluate((el) => document.activeElement === el));
        await page.keyboard.press("Home");
        await settle(page);
        await atView("overview", "idle");
        assert.ok(
          await dialog.locator(".viewer-stage").evaluate((el) => document.activeElement === el),
        );
        assert.equal(await dialog.locator("[data-arrow]:visible").count(), 0);
      }

      const start = campusRequests.length;
      if (name === "desktop") {
        // Interrupt an animated flight before the camera reaches the plaza.
        await area("study").click();
        await dialog.locator(".viewer-stage[data-moving]").waitFor({ timeout: 2000 });
        await enterArea("life");
        await dialog.getByRole("button", { name: "Reset view" }).click();
        await atView("overview", "idle");
      }
      if (options.hasTouch) {
        await pin("study").tap();
      } else {
        await pin("study").focus();
        await page.keyboard.press("Enter");
      }
      await atView("area-study", "idle");
      assert.equal(campusRequests.length, start, "area pins only frame the base model");
      await landmark("dezhong").click();
      await atView("dezhong", "ready");
      await checkCloseup("dezhong");
      await checkCloseup("dezhong", yard);
      const courts = await shot(canvas);
      assert.notEqual(courts, initial, `${at}: courts framed`);
      await enterArea("study", () => back.click());
      await landmark("courts").focus();
      await page.keyboard.press("Enter");
      await atView("courts", "ready");
      assert.deepEqual(
        campusRequests.slice(start),
        [asset("courts.glb")],
        "back reuses loaded detail",
      );
      await closeup.click();
      await still(page);
      await yard.focus();
      await page.keyboard.press("Enter");
      await atView("courts", "ready");
      assert.equal(await yard.getAttribute("data-yard"), "true");
      assert.equal(await closeup.getAttribute("data-closeup"), "false");
      assert.ok(await yard.evaluate((button) => button === document.activeElement));
      const bridgeStart = campusRequests.length;
      await next.click();
      await atView("skybridge", "ready");
      assert.deepEqual(await visibleStops(), ["courts", "senxun"]);
      assert.equal(await closeup.count(), 0);
      await next.click();
      await atView("senxun", "ready");
      await checkCloseup("senxun", yard);
      await previous.click();
      await atView("skybridge", "ready");
      assert.equal(campusRequests.length, bridgeStart, "the walkway shares both buildings’ detail");
      const intlStart = campusRequests.length;
      await visit("international");
      assert.notEqual(await shot(canvas), courts, `${at}: courtyard perspective`);
      await checkCloseup("international");
      await checkCloseup("international", gate);
      await closeup.click();
      await still(page);
      await gate.focus();
      await page.keyboard.press("Enter");
      await atView("international", "ready");
      assert.equal(await gate.getAttribute("data-gate"), "true");
      assert.equal(await closeup.getAttribute("data-closeup"), "false");
      const caption = dialog.locator(".viewer-description");
      assert.match(await caption.innerText(), /国际部入口连廊|International entrance walkway/);
      assert.match(
        await caption.innerText(),
        /International Department of Guiyang No[.]1 High School/,
      );
      await closeup.click();
      await atView("international", "ready");
      assert.equal(await gate.getAttribute("data-gate"), "false");
      assert.equal(await closeup.getAttribute("data-closeup"), "true");
      assert.match(await caption.innerText(), /integrity/);
      assert.doesNotMatch(
        await caption.innerText(),
        /国际部入口连廊|International entrance walkway/,
      );
      await next.click();
      await atView("international-dining", "ready");
      await checkCloseup("international-dining");
      await previous.click();
      await atView("international", "ready");
      assert.equal(await closeup.getAttribute("data-closeup"), "false");
      assert.deepEqual(
        campusRequests.slice(intlStart),
        [asset("courts.glb")],
        `${at}: reuse active detail`,
      );
      await closeup.focus();
      await page.keyboard.press("Home");
      await atView("overview", "idle");
      assert.ok(
        await dialog.locator(".viewer-stage").evaluate((el) => el === document.activeElement),
      );
      await settle(page);
      assert.equal(
        await shot(canvas),
        initial,
        `${at}: overview restores original geometry and camera`,
      );

      if (name === "phone") {
        await page.setViewportSize({ width: 844, height: 390 });
        await enterArea("study");
        const visibleTarget = await landmark("academy").evaluate((button) => {
          const { left, right, top, bottom } = button.getBoundingClientRect();
          const strip = button.closest(".viewer-stage").getBoundingClientRect();
          const x = Math.max(0, left, strip.left);
          const y = Math.max(0, top, strip.top);
          const width = Math.min(innerWidth, right, strip.right) - x;
          const height = Math.min(innerHeight, bottom, strip.bottom) - y;
          return (
            width >= 44 &&
            height >= 44 &&
            button.contains(document.elementFromPoint(x + width / 2, y + height / 2))
          );
        });
        assert.ok(visibleTarget, "844×390: academy has a visible 44px touch target");
        await visit("academy");
        await page.setViewportSize({ width: 568, height: 320 });
        await visit("international");
        const controls = await dialog.locator(".viewer-controls").boundingBox();
        const body = await dialog.locator(".viewer-body").boundingBox();
        assert.ok(
          controls.y + controls.height <= body.y + body.height + 1,
          "568×320: toolbar is visible without scrolling the canvas",
        );
        // Text zoom changes rem-based sizing without changing viewport media queries.
        for (const [width, height, scale] of [
          [568, 320, 150],
          [568, 320, 200],
          [640, 320, 200],
          [667, 375, 200],
          [844, 390, 200],
        ]) {
          await page.setViewportSize({ width, height });
          const zoom = await page.addStyleTag({
            content: `html { font-size: ${scale}% !important }`,
          });
          const stops =
            width === 568 && scale === 200
              ? ["international", "international-dining", "entrance", "history", "courts"]
              : ["international"];
          for (const stop of stops) {
            await visit(stop);
            await settle(page);
            const visible = await dialog.locator(".viewer-body").evaluate((element) => {
              const body = element.getBoundingClientRect();
              const rect = (selector) => element.querySelector(selector).getBoundingClientRect();
              const canvas = rect("canvas");
              const list = rect(".viewer-places");
              const selected = rect('[data-area][aria-current="true"]');
              const caption = rect(".viewer-description");
              const tools = rect(".viewer-tools");
              return (
                element.scrollHeight <= element.clientHeight + 1 &&
                canvas.height >= 100 &&
                canvas.top >= body.top - 1 &&
                canvas.right <= list.left + 1 &&
                selected.top >= list.top - 1 &&
                selected.bottom <= caption.top + 1 &&
                selected.height >= 44 &&
                tools.height >= 44 &&
                tools.left >= 0 &&
                tools.right <= list.left + 1 &&
                tools.bottom <= body.bottom + 1
              );
            });
            assert.ok(visible, `${width}×${height} at ${scale}%: canvas, ${stop} and tools fit`);
            if (stop === "international" && width === 568 && scale === 200) {
              await checkCloseup(stop, gate);
              await checkCloseup(stop);
            }
            if (stop === "international-dining") await checkCloseup(stop);
            if (stop === "courts") {
              await checkCloseup(stop, yard);
              await checkCloseup(stop);
            }
            if (stop === "history") {
              await closeup.click();
              await settle(page);
              const arrows = dialog.locator("[data-landmark][data-arrow]:visible");
              assert.equal(await arrows.count(), 3);
              // The six overhead panels span the central third of this short
              // canvas, one third down from the top. Check the actual controls
              // since our pixel comparisons otherwise hide the entire pin layer.
              const stage = await canvas.boundingBox();
              for (const arrow of await arrows.all()) {
                const box = await arrow.boundingBox();
                assert.ok(
                  box.x + box.width <= stage.x + stage.width / 3 ||
                    box.x >= stage.x + (stage.width * 2) / 3 ||
                    box.y >= stage.y + stage.height * 0.4,
                  "Gate 3: arrow clears the soffit inscription",
                );
                assert.equal(await arrow.getAttribute("data-compact"), "");
              }
              await closeup.click();
              await settle(page);
            }
          }
          await zoom.evaluate((style) => style.remove());
        }
        await page.setViewportSize({ width: 320, height: 812 });
        const largeType = await page.addStyleTag({
          content: "html { font-size: 200% !important }",
        });
        await visit("academy");
        await settle(page);
        const fits = await dialog.locator(".viewer-body").evaluate((element) => {
          const selected = element.querySelector('[data-area][aria-current="true"]');
          return (
            element.scrollHeight <= element.clientHeight + 1 &&
            element.querySelector("canvas").clientHeight >= 100 &&
            [selected, ...selected.querySelectorAll("*")].every(
              (part) => part.scrollWidth <= part.clientWidth + 1,
            )
          );
        });
        assert.ok(fits, "320px at 200%: academy label, stage and controls fit");
        await visit("dezhong");
        await yard.tap();
        await atView("dezhong", "ready");
        assert.equal(await yard.getAttribute("data-yard"), "true");
        await yard.focus();
        await page.keyboard.press("Home");
        await atView("overview", "idle");
        assert.ok(
          await dialog.locator(".viewer-stage").evaluate((el) => el === document.activeElement),
        );
        await largeType.evaluate((style) => style.remove());
        await page.setViewportSize({ width: options.width, height: options.height });
      }

      if (name === "desktop") {
        // Hold a detail request open across two stops, then leave that zone.
        const release = Promise.withResolvers();
        const hill = asset("hill.glb");
        const canceled = [];
        page.on("requestfailed", (request) => canceled.push(request.url()));
        await page.route(
          hill,
          async (route) => {
            await release.promise;
            await route.continue();
          },
          { times: 1 },
        );
        try {
          await visit("science", "loading");
          await dialog.locator(".viewer-progress [role=progressbar]").waitFor();
          await next.click();
          await atView("music", "loading");
          await next.click();
          await atView("academy", "loading");
          assert.match(
            await dialog.locator(".viewer-progress").innerText(),
            /Downloading model/,
            "switching within the pending zone preserves download progress",
          );
          assert.equal(
            campusRequests.filter((url) => url === hill).length,
            1,
            "reuse pending detail",
          );
          await enterArea("study", () => back.click());
        } finally {
          release.resolve();
        }
        await visit("east");
        const sportsStart = campusRequests.length;
        await enterArea("east", () => back.click());
        await landmark("basketball").click();
        await atView("basketball", "ready");
        await checkCloseup("basketball");
        await next.click();
        await atView("south-courts", "ready");
        assert.equal(campusRequests.length, sportsStart, "east stops reuse one sports detail");
        await changed("Gyms and pool", () => visit("sport"));
        await checkCloseup("sport");
        await visit("west");
        await checkCloseup("west");
        assert.ok(canceled.includes(hill), "leaving hill aborts its download");
        assert.deepEqual(campusRequests.slice(sportsStart), [asset("sport.glb")]);
        await visit("library");
        await checkCloseup("library");
        await visit("science");
        const hallsStart = campusRequests.length;
        await checkCloseup("science");
        assert.equal(await landmark("music").getAttribute("data-arrow"), null);
        await landmark("music").click();
        await atView("music", "ready");
        assert.equal(await landmark("science").getAttribute("data-arrow"), null);
        await checkCloseup("music");
        assert.equal(campusRequests.length, hallsStart, "both halls reuse the loaded hill model");
        await changed("Zhengben Academy", () => visit("academy"));
        await checkCloseup("academy");
        await visit("library");
        assert.equal(campusRequests.filter((url) => url === hill).length, 2);
        const lifeStart = campusRequests.length;
        await visit("lake");
        await visit("dining");
        await checkCloseup("dining");
        assert.deepEqual(campusRequests.slice(lifeStart), [hill]);

        // A truncated response tests decode failure without an expected HTTP console error.
        await page.route(
          asset("courts.glb"),
          (route) => route.fulfill({ contentType: "model/gltf-binary", body: "glTF" }),
          { times: 1 },
        );
        await visit("courts", "failed");
        assert.equal(await closeup.count(), 0);
        await dialog.locator(".viewer-retry").click();
        await atView("courts", "ready");
        assert.equal(await yard.getAttribute("data-yard"), "false");
        const plaza = asset("plaza.glb");
        await page.route(
          plaza,
          (route) => route.fulfill({ contentType: "model/gltf-binary", body: "glTF" }),
          { times: 1 },
        );
        await visit("entrance", "failed");
        assert.equal(await dialog.locator(".viewer-body").getAttribute("data-status"), "ready");
        await changed("zoom after failed detail", () =>
          dialog.getByRole("button", { name: "Zoom in" }).click(),
        );
        await dialog.locator(".viewer-retry").click();
        await atView("entrance", "ready");
        assert.equal(await dialog.locator(".viewer-retry").count(), 0);
        await changed("Yiqun Building", () => visit("admin"));
        assert.equal(campusRequests.filter((url) => url === plaza).length, 2);
        await dialog.getByRole("button", { name: "Reset view" }).click();
        await atView("overview", "idle");
        await settle(page);
        assert.equal(await shot(canvas), initial, "reset after retry");

        // Traverse across all area boundaries, including both wrap directions.
        await previous.focus();
        await page.keyboard.press("Space");
        await atView("international-life", "ready");
        await next.click();
        await atView("overview", "idle");
        for (const stop of Object.values(itinerary).flat()) {
          await next.click();
          await atView(stop, "ready");
          if (stop === "history" || stop === "entrance") await checkCloseup(stop);
        }
        await next.click();
        await atView("overview", "idle");
        await settle(page);
        assert.equal(
          await shot(canvas),
          initial,
          "next after international residences restores the overview",
        );
        await visit("admin");
        const academy = landmark("academy");
        const pointer = () => academy.evaluate((el) => getComputedStyle(el, "::before").rotate);
        assert.equal(await academy.getAttribute("data-arrow"), "");
        const before = await pointer();
        await academy.focus();
        await page.keyboard.press("ArrowRight");
        await settle(page);
        assert.notEqual(await pointer(), before, "the academy pointer tracks the camera");
        await page.keyboard.press("Enter");
        await atView("academy", "ready");
        await landmark("library").click();
        await atView("library", "ready");
        await landmark("west").click();
        await atView("west", "ready");
        await enterArea("west", () => back.click());
      }

      // Esc closes, focus returns to the trigger, and reopening works.
      await page.keyboard.press("Escape");
      await dialog.waitFor({ state: "hidden" });
      await dialog.locator("canvas").waitFor({ state: "detached", timeout: 3000 });
      await page.waitForFunction(() => document.activeElement?.matches("button.viewer-trigger"));
      await trigger.click();
      await dialog.locator("canvas").waitFor({ timeout: 20000 });
      await dialog.getByRole("button", { name: "Close 3D viewer" }).click();
      await dialog.waitFor({ state: "hidden" });
      await dialog.locator("canvas").waitFor({ state: "detached", timeout: 3000 });
      await page.waitForFunction(() => document.activeElement?.matches("button.viewer-trigger"));
      if (options.width > 640) {
        // Light dismiss: a press on the backdrop closes the dialog and disposes the view.
        await trigger.click();
        await dialog.locator("canvas").waitFor({ timeout: 20000 });
        await page.mouse.click(4, 4);
        await dialog.waitFor({ state: "hidden" });
        await dialog.locator("canvas").waitFor({ state: "detached", timeout: 3000 });
        await page.waitForFunction(() =>
          document.activeElement?.matches("button.viewer-trigger"),
        );
      }
      if (name === "desktop") {
        // Older cached overviews have the same hero camera but no detail zones.
        await page.route(
          asset("yizhong.glb"),
          async (route) => {
            const response = await route.fetch();
            const body = await response.body();
            const offset = body.indexOf("zone_hill");
            assert.ok(offset >= 0);
            body.write("zone_void", offset);
            await route.fulfill({ response, body });
          },
          { times: 1 },
        );
        await trigger.click();
        await dialog.locator('.viewer-body[data-status="failed"]').waitFor({ timeout: 15000 });
        assert.ok(await dialog.locator(".viewer-poster").isVisible());
        assert.equal(
          await dialog.locator("canvas, [data-landmark]:visible, [data-pin]:visible").count(),
          0,
        );
        await page.keyboard.press("Escape");
      }
      assert.deepEqual(errors, [], `${at}: no console errors`);
    } finally {
      await context.close();
    }
  }

  // Exercise the localized map with motion disabled. Observe the attribute
  // throughout the interaction so even a short, unintended flight is detected.
  const reduced = await browser.newContext({
    viewport: { width: 390, height: 844 },
    hasTouch: true,
    isMobile: true,
    reducedMotion: "reduce",
  });
  try {
    const page = await reduced.newPage();
    await page.goto(`${base}/`, { waitUntil: "networkidle" });
    await page.getByRole("button", { name: "进入 3D 导览" }).tap();
    const dialog = page.locator("dialog[open].viewer-dialog");
    await dialog.locator('.viewer-body[data-status="ready"]').waitFor();
    const stage = dialog.locator(".viewer-stage");
    await stage.evaluate((el) => {
      const observer = new MutationObserver(() => {
        el.dataset.unexpectedMotion = "true";
        observer.disconnect();
      });
      observer.observe(el, { attributes: true, attributeFilter: ["data-moving"] });
    });
    await stage.locator('[data-pin="study"]:visible').tap();
    await dialog.locator('[data-view="area-study"][data-detail-status="idle"]').waitFor();
    await dialog.getByRole("button", { name: "下一站", exact: true }).tap();
    await dialog.locator('[data-view="entrance"][data-detail-status="ready"]').waitFor();
    const nearby = (id) => stage.locator(`[data-landmark="${id}"]:visible`);
    const go = async (id) => {
      await nearby(id).tap();
      await dialog.locator(`[data-view="${id}"][data-detail-status="ready"]`).waitFor();
    };
    const left = nearby("dezhong"),
      middle = nearby("admin"),
      right = nearby("courts");
    assert.ok((await left.boundingBox()).x < (await middle.boundingBox()).x);
    assert.ok((await middle.boundingBox()).x < (await right.boundingBox()).x);
    assert.equal(await right.getAttribute("data-arrow"), null);
    await dialog.getByRole("button", { name: "向右旋转" }).tap();
    await stage.locator('[data-landmark="courts"][data-arrow]:visible').waitFor();
    await dialog.getByRole("button", { name: "向左旋转" }).tap();
    await stage.locator('[data-landmark="courts"]:not([data-arrow]):visible').waitFor();
    await go("dezhong");
    await go("entrance");
    await go("courts");
    // At maximum zoom the caption would cover the badminton court. The
    // directional button must still be tappable, and the return trip restores it.
    const senxun = nearby("senxun");
    assert.equal(await senxun.getAttribute("data-compact"), null);
    await stage.focus();
    for (let i = 0; i < 8; i++) await page.keyboard.press("+");
    await stage.locator('[data-landmark="senxun"][data-arrow][data-compact]:visible').waitFor();
    await go("senxun");
    await go("courts");
    assert.equal(await senxun.getAttribute("data-compact"), null);
    await go("skybridge");
    await go("senxun");
    await go("skybridge");
    await go("courts");
    await go("admin");
    await stage.locator('[data-landmark="academy"][data-arrow]:visible').waitFor();
    await go("academy");
    await dialog.locator("[data-back]").tap();
    await dialog.locator('[data-view="area-study"]').waitFor();
    await dialog.getByRole("button", { name: "返回校园全景" }).tap();
    await dialog.locator('[data-view="overview"]').waitFor();
    for (const [area, stop, numbers] of [
      ["life", "residences", [1, 2, 3, 4, 5, 6, 7, 8, 9]],
      ["intl", "international-life", [10, 11]],
    ]) {
      await stage.locator(`[data-pin="${area}"]:visible`).tap();
      await stage.locator(`[data-landmark="${stop}"]:visible`).tap();
      await dialog.locator(`[data-view="${stop}"][data-detail-status="ready"]`).waitFor();
      const tags = stage.locator("[data-dorm]:visible");
      await tags.first().waitFor();
      assert.deepEqual((await tags.allTextContents()).map(Number), numbers);
      if (stop === "residences") {
        await page.setViewportSize({ width: 375, height: 617 });
        await settle(page);
        assert.deepEqual((await tags.allTextContents()).map(Number), numbers);
        await page.setViewportSize({ width: 390, height: 844 });
        await settle(page);
      }
      await dialog.getByRole("button", { name: "返回分区" }).tap();
      await dialog.getByRole("button", { name: "返回校园全景" }).tap();
      assert.equal(await tags.count(), 0);
    }
    await page.getByRole("button", { name: "下一站", exact: true }).tap();
    await dialog.locator('[data-view="lake"][data-detail-status="ready"]').waitFor();
    await page.getByRole("button", { name: "重置视图", exact: true }).tap();
    await dialog.locator('[data-view="overview"]').waitFor();
    assert.equal(await stage.getAttribute("data-unexpected-motion"), null);
  } finally {
    await reduced.close();
  }

  // Without any GPU API the poster and a polite status remain and nothing throws.
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
  });
  try {
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.addInitScript(() => {
      Object.defineProperty(navigator, "gpu", { value: undefined });
      HTMLCanvasElement.prototype.getContext = () => null;
    });
    await page.goto(`${base}${path}`, { waitUntil: "networkidle" });
    await page.getByRole("button", { name: "Explore in 3D" }).click();
    const dialog = page.locator("dialog.viewer-dialog");
    await dialog
      .getByText("3D is not supported on this device — showing the poster.")
      .waitFor({ timeout: 20000 });
    assert.equal(await dialog.locator("canvas").count(), 0);
    assert.equal(await dialog.locator(".viewer-poster").isVisible(), true);
    assert.equal(await dialog.getByRole("button", { name: "Zoom in" }).count(), 0);
    await page.keyboard.press("Escape");
    assert.deepEqual(errors, []);
  } finally {
    await context.close();
  }
}
