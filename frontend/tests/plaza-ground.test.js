import { expect } from "@std/expect";
import {
  onPlaza,
  plazaHeading,
  plazaStart,
  slideOnPlaza,
} from "../src/scenes/plaza-ground";

// Points in the same plan frame as architecture.py's plaza and passage.
function point(east, south) {
  const c = Math.cos(0.035), s = Math.sin(0.035);
  return {
    x: 291 + east * c - south * s,
    z: 458 + east * s + south * c,
  };
}

function expectPoint(actual, expected) {
  expect(actual.x).toBeCloseTo(expected.x, 8);
  expect(actual.z).toBeCloseTo(expected.z, 8);
}

Deno.test("the plaza walk starts on the diamond facing Yiqun's passage", () => {
  expectPoint(plazaStart, point(0, 46.8));
  for (const d of [0, 9.79, 19, 23]) {
    const forward = {
      x: plazaStart.x - Math.sin(plazaHeading) * d,
      z: plazaStart.z - Math.cos(plazaHeading) * d,
    };
    expect(onPlaza(forward)).toBe(true);
    expectPoint(forward, point(0, 46.8 - d));
    expectPoint(slideOnPlaza(plazaStart, forward), forward);
  }
});

Deno.test("the trial excludes the stairs, pots, books, pool slope and flag terrace", () => {
  for (const side of [-1, 1]) {
    expect(onPlaza(point(side * 8, 23))).toBe(false);
    expect(onPlaza(point(side * 2.964, 22.84))).toBe(false);
    expect(onPlaza(point(side * 21.84, 36))).toBe(false);
    expect(onPlaza(point(side * 14.3, 32.4))).toBe(true);
  }
  expect(onPlaza(point(0, 59.2))).toBe(false);
  expect(onPlaza(point(0, 69.61))).toBe(false);
  expect(onPlaza({ x: NaN, z: 500 })).toBe(false);
});

Deno.test("movement slides along the rotated boundary and stops at either corner", () => {
  for (const side of [-1, 1]) {
    const edge = slideOnPlaza(plazaStart, point(side * 28, 39));
    expect(onPlaza(edge)).toBe(true);
    expectPoint(edge, point(side * 20.5, 39));
    for (const [beyond, limit] of [[-100, 23.6], [200, 58.6]]) {
      const corner = slideOnPlaza(edge, point(side * 70, beyond));
      expect(onPlaza(corner)).toBe(true);
      expectPoint(corner, point(side * 20.5, limit));
      expectPoint(slideOnPlaza(corner, plazaStart), plazaStart);
    }
  }
});
