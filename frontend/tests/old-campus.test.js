import { expect } from "@std/expect";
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

Deno.test("Xingtan Lane keeps the same four areas, 17 stops and cameras across locales", () => {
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
  for (
    const [
      i,
      { label, description, closeup, yard, ...view },
    ] of zh.landmarks.entries()
  ) {
    const {
      label: name,
      description: text,
      closeup: detail,
      yard: alternate,
      ...other
    } = en.landmarks[i];
    expect(other).toEqual(view);
    expect(name).not.toBe(label);
    expect(text).not.toBe(description);
    for (
      const [local, translated] of [
        [closeup, detail],
        [yard, alternate],
      ]
    ) {
      if (local) {
        expect(translated).toEqual({ ...local, label: expect.any(String) });
        expect(translated.label).not.toBe(local.label);
      } else expect(translated).toBeUndefined();
    }
  }
});

Deno.test("four old campus stops offer two distinct angles, including the lightwell", () => {
  for (const campus of [zh, en]) {
    const pairs = campus.landmarks.filter(({ yard }) => yard);
    expect(ids(pairs)).toEqual([
      "old-gate",
      "old-main",
      "square-block",
      "old-gym",
    ]);
    for (const { closeup, yard } of pairs) {
      expect(closeup.target).not.toEqual(yard.target);
      expect(closeup.label).not.toBe(yard.label);
    }
    const gate = pairs.find(({ id }) => id === "old-gate");
    expect(gate.description).toContain("贵阳第一中学");
    const block = pairs.find(({ id }) => id === "square-block");
    expect(block.closeup.label).toBe(campus === zh ? "俯看天井" : "Lightwell");
  }
});

Deno.test("all old campus links are reversible and stay on the bridge's connected route", () => {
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

Deno.test("area pins reveal top-level stops before the bridge and fountain reveal their children", () => {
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

Deno.test("shared links survive language changes and foreign campus fragments reset to overview", () => {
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
  for (const view of views(guanshanhu)) {
    expect(readView(fragment(view), zh)).toBe("overview");
  }
});

Deno.test("old names, pinyin and alternate labels resolve within the active campus", () => {
  for (
    const [local, other] of [
      [zh, en],
      [en, zh],
    ]
  ) {
    const index = buildSearchIndex(
      local.landmarks,
      [...other.landmarks].reverse(),
    );
    const lookup = (query) => ids(searchCampus(index, query));
    for (const { id, label } of [...local.landmarks, ...other.landmarks]) {
      expect(lookup(label)[0]).toBe(id);
    }
    for (
      const [query, id] of [
        ["蟾宫桥", "yizhong-bridge"],
        ["chán gōng qiáo", "yizhong-bridge"],
        ["Xingtan Lane", "old-gate"],
        ["貴陽第一中學", "old-gate"],
        ["贵阳第一中学", "old-gate"],
        ["南明河", "promenade"],
        ["校训", "old-main"],
        ["办公楼", "old-main"],
        ["ban gong lou", "old-main"],
        ["旗杆", "old-main"],
        ["天井", "square-block"],
        ["tian jing", "square-block"],
        ["lightwell", "square-block"],
        ["主楼背面", "square-block"],
        ["喷泉", "old-fountain"],
        ["石榴", "old-fruit"],
        ["soccer", "old-pitch"],
        ["tyg", "old-gym"],
        ["swimming pool", "old-pool"],
      ]
    ) {
      expect(lookup(query)[0]).toBe(id);
    }
    expect(lookup("丫丫湖")).toEqual([]);
  }
  const modern = buildSearchIndex(
    guanshanhu.landmarks,
    guiyangCampus("en", path).landmarks,
  );
  expect(ids(searchCampus(modern, "喷泉"))).toEqual(["entrance"]);
  expect(searchCampus(modern, "蟾宫桥")).toEqual([]);
});
