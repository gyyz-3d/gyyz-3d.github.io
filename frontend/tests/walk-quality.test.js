import { expect } from "@std/expect";
import { walkQuality } from "../src/scenes/walk-quality";

function run(quality, fps, seconds) {
  for (let i = 0; i < fps * seconds; i++) quality.sample(1000 / fps);
}

Deno.test("automatic walking quality aims for 30 fps on phones and 60 on desktops", () => {
  const mobile = walkQuality(true, () => {});
  const desktop = walkQuality(false, () => {});
  for (const quality of [mobile, desktop]) {
    expect(quality.ratio()).toBe(2);
    run(quality, 30, 2);
  }
  expect(mobile.ratio()).toBe(2);
  expect(desktop.ratio()).toBe(1.75);
});

Deno.test("short drops and interrupted measurements do not reduce quality", () => {
  const quality = walkQuality(true, () => {});
  run(quality, 20, 1);
  quality.pause();
  run(quality, 20, 1);
  run(quality, 40, 1);
  quality.sample(3000);
  run(quality, 40, 2);
  expect(quality.ratio()).toBe(2);
});

Deno.test("automatic resolution recovers gradually after a sustained slowdown", () => {
  let warnings = 0;
  const quality = walkQuality(false, () => warnings++);
  run(quality, 20, 12);
  quality.pause();
  expect(quality.ratio()).toBe(0.75);
  run(quality, 60, 5);
  expect(quality.ratio()).toBe(0.75);
  run(quality, 60, 2);
  expect(quality.ratio()).toBe(1);
  run(quality, 60, 40);
  expect(quality.ratio()).toBe(2);
  expect(warnings).toBe(0);
});

Deno.test("manual walking quality never changes and warns at most once per visit", () => {
  let warnings = 0;
  const quality = walkQuality(true, () => warnings++);
  quality.select("high");
  run(quality, 10, 2);
  expect(warnings).toBe(0);
  run(quality, 10, 2);
  expect(warnings).toBe(1);
  for (
    const [mode, ratio] of Object.entries({
      low: 0.75,
      medium: 1,
      high: 1.5,
      ultra: 2,
    })
  ) {
    quality.select(mode);
    run(quality, 10, 5);
    quality.pause();
    run(quality, 60, 8);
    expect(quality.ratio()).toBe(ratio);
  }
  quality.select("auto");
  run(quality, 20, 2);
  expect(quality.ratio()).toBeLessThan(2);
  expect(warnings).toBe(1);
});
