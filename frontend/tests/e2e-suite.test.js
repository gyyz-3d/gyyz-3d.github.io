import { expect } from "@std/expect";
import { selectSuite } from "./e2e.mjs";

const smokeNames = [
  "first visit analytics notice",
  "progressive pins and zoom",
  "unsupported browser and retry",
  "old campus entry, sharing, search and campus switch",
  "desktop tour and detail retry",
  "mobile touch tour",
];

Deno.test("smoke runs only the six core scenarios without standalone analytics", () => {
  const suite = selectSuite("smoke");
  expect(suite.scenarios.map(({ name }) => name)).toEqual(smokeNames);
  expect(suite.analytics).toBe(false);
});

Deno.test("full is the default and includes smoke, all landmarks, routes and analytics", () => {
  const suite = selectSuite();
  const names = suite.scenarios.map(({ name }) => name);
  expect(suite.mode).toBe("full");
  expect(suite.analytics).toBe(true);
  expect(selectSuite("full").scenarios.map(({ name }) => name)).toEqual(names);
  expect(names.filter((name) => smokeNames.includes(name))).toEqual(smokeNames);
  expect(new Set(names).size).toBe(names.length);
  expect(names.length).toBeGreaterThanOrEqual(45);
  expect(names.filter((name) => /\d+ landmark links$/.test(name))).toHaveLength(
    4,
  );
  expect(names.filter((name) => name.includes(" route /"))).toHaveLength(20);
  expect(names.filter((name) => name.startsWith("plaza walk "))).toEqual([
    "plaza walk /tour/ mobile=false",
    "plaza walk /tour/ mobile=true",
    "plaza walk /en/tour/ mobile=false",
    "plaza walk /en/tour/ mobile=true",
  ]);
});

Deno.test("invalid E2E modes fail before launching a browser", () => {
  for (const mode of ["", "quick", "FULL"]) {
    expect(() => selectSuite(mode)).toThrow("Unknown E2E mode");
  }
});
