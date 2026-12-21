import { expect, test } from "bun:test";
import { fragment, readView } from "../src/scenes/campus-address";
import {
  neighbors,
  showPin,
  zoomDestination,
} from "../src/scenes/campus-navigation";
import { buildSearchIndex, searchCampus } from "../src/scenes/campus-search";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldCampus } from "../src/scenes/old-campus";

const path = (url) => `/preview${url}`;
const zh = oldCampus("zh", path);
const en = oldCampus("en", path);
const guanshanhu = guiyangCampus("zh", path);
const byArea = {
  river: [
    "yizhong-bridge",
    "bridge-deck",
    "old-gate",
    "ribbon-block",
    "promenade",
  ],
  class: [
    "old-main",
    "old-fountain",
    "old-fruit",
    "right-wing",
    "left-wing",
    "square-block",
  ],
  field: ["old-track", "old-pitch", "tree-walk"],
  hall: ["old-gym", "old-courts", "old-pool"],
};
const stops = Object.values(byArea).flat();
const ids = (views) => views.map(({ id }) => id);

test("Xingtan Lane keeps the same four areas, 17 stops and cameras across locales", () => {
  for (const campus of [zh, en]) {
    expect(campus.id).toBe("xingtan");
    expect(campus.model).toBe(path("/campus-preview/xingtan-yizhong.glb"));
    expect(campus.poster).toBe(path("/campus-preview/xingtan-yizhong.webp"));
    expect(ids(campus.areas)).toEqual(Object.keys(byArea));
    expect(ids(campus.landmarks)).toEqual(stops);
    for (const { area, zone, url, id } of campus.landmarks) {
      expect(byArea[area]).toContain(id);
      expect(zone).toBe(area);
      expect(url).toBe(path(`/campus-preview/xingtan-${zone}.glb`));
    }
  }
  for (const [i, { label, summary, ...area }] of zh.areas.entries()) {
    const { label: name, summary: text, ...other } = en.areas[i];
    expect(other).toEqual(area);
    expect(name).not.toBe(label);
    expect(text).not.toBe(summary);
  }
  for (const [
    i,
    { label, description, closeup, ...view },
  ] of zh.landmarks.entries()) {
    const {
      label: name,
      description: text,
      closeup: detail,
      ...other
    } = en.landmarks[i];
    expect(other).toEqual(view);
    expect(name).not.toBe(label);
    expect(text).not.toBe(description);
    if (closeup) {
      expect(detail).toEqual({ ...closeup, label: expect.any(String) });
      expect(detail.label).not.toBe(closeup.label);
    } else expect(detail).toBeUndefined();
  }
});

test("all old campus links are reversible and stay on the bridge's connected route", () => {
  const reached = new Set(["yizhong-bridge"]);
  for (const id of reached) {
    const links = neighbors.get(id);
    expect(links.size).toBeGreaterThanOrEqual(2);
    for (const next of links) {
      expect(next).not.toBe(id);
      expect(neighbors.get(next).has(id)).toBe(true);
      reached.add(next);
    }
  }
  expect([...reached].sort()).toEqual([...stops].sort());
});

test("area pins reveal top-level stops before the bridge and fountain reveal their children", () => {
  const children = zh.landmarks.filter((pin) => pin.parent);
  expect(children.map(({ id, parent }) => [id, parent])).toEqual([
    ["bridge-deck", "yizhong-bridge"],
    ["old-fruit", "old-fountain"],
  ]);
  expect(zh.landmarks.filter((pin) => showPin(pin))).toEqual([]);
  const childIds = ids(children);
  for (const area of zh.areas) {
    expect(showPin(area)).toBe(true);
    const visible = zh.landmarks.filter((pin) => showPin(pin, area.id));
    expect(ids(visible)).toEqual(
      byArea[area.id].filter((id) => !childIds.includes(id)),
    );
  }
  for (const child of children) {
    const parent = zh.landmarks.find(({ id }) => id === child.parent);
    expect(parent.url).toBe(child.url);
    for (const stop of zh.landmarks) {
      expect(showPin(child, stop.area, stop)).toBe(stop.id === parent.id);
    }
    expect(zoomDestination(2, parent.area, parent, child.id)).toBe(child.id);
    expect(zoomDestination(0.7, child.area, child)).toBe(parent.id);
  }
});

test("shared links survive language changes and foreign campus fragments reset to overview", () => {
  expect(fragment("area-river")).toBe("#zone=river");
  expect(fragment("old-fruit")).toBe("#landmark=old-fruit");
  const views = (campus) => [
    ...campus.areas.map(({ id }) => "area-" + id),
    ...ids(campus.landmarks),
  ];
  for (const view of views(zh)) {
    expect(readView(fragment(view), zh)).toBe(view);
    expect(readView(fragment(view), en)).toBe(view);
    expect(readView(fragment(view), guanshanhu)).toBe("overview");
  }
  for (const view of views(guanshanhu))
    expect(readView(fragment(view), zh)).toBe("overview");
});

test("old names, pinyin and alternate labels resolve within the active campus", () => {
  for (const [local, other] of [
    [zh, en],
    [en, zh],
  ]) {
    const index = buildSearchIndex(
      local.landmarks,
      [...other.landmarks].reverse(),
    );
    const lookup = (query) => ids(searchCampus(index, query));
    for (const { id, label } of [...local.landmarks, ...other.landmarks]) {
      expect(lookup(label)[0]).toBe(id);
    }
    for (const [query, id] of [
      ["蟾宫桥", "yizhong-bridge"],
      ["chán gōng qiáo", "yizhong-bridge"],
      ["Xingtan Lane", "old-gate"],
      ["南明河", "promenade"],
      ["校训", "old-main"],
      ["喷泉", "old-fountain"],
      ["石榴", "old-fruit"],
      ["soccer", "old-pitch"],
      ["tyg", "old-gym"],
      ["swimming pool", "old-pool"],
    ])
      expect(lookup(query)[0]).toBe(id);
    expect(lookup("丫丫湖")).toEqual([]);
  }
  const modern = buildSearchIndex(
    guanshanhu.landmarks,
    guiyangCampus("en", path).landmarks,
  );
  expect(ids(searchCampus(modern, "喷泉"))).toEqual(["entrance"]);
  expect(searchCampus(modern, "蟾宫桥")).toEqual([]);
});
