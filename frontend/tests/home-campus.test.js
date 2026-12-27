import { expect } from "@std/expect";
import { readFileSync, statSync } from "node:fs";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { guiyangCampus } from "../src/scenes/guiyang-campus";
import { oldZones, zones } from "./campus-assets.mjs";

Deno.test("Guiyang has five localized areas and 81 stops sharing seventeen detail assets", () => {
  const path = (url) => `/preview${url}`;
  const en = guiyangCampus("en", path);
  const zh = guiyangCampus("zh", path);
  expect(en.areas.map(({ id }) => id)).toEqual([
    "life",
    "west",
    "study",
    "east",
    "intl",
  ]);
  expect(en.areas.map(({ anchor }) => anchor)).toEqual(
    zh.areas.map(({ anchor }) => anchor),
  );
  expect(
    zh.landmarks.filter((v) => !v.parent && v.pinLabel).map((v) => v.label),
  ).toEqual([
    "高三组团 · 德忠楼",
    "高二组团 · 其毅楼",
    "高一组团 · 森璕楼",
  ]);
  for (const campus of [en, zh]) {
    expect(campus.overview.id).toBe("overview");
    expect(campus.landmarks).toHaveLength(81);
    expect(new Set(campus.landmarks.map(({ id }) => id)).size).toBe(81);
    expect(
      new Set(campus.landmarks.map(({ target }) => target.join(","))).size,
    ).toBe(81);
    for (const stop of campus.landmarks) {
      if (stop.area === "east") expect(stop.zone).toBe("east-sport");
      else expect(stop.zone).not.toBe("east-sport");
      if (stop.area === "west") expect(stop.zone).toBe("sport");
      if (["history", "history-wall", "mofan"].includes(stop.id)) {
        expect(stop.zone).toBe("history");
      }
      if (stop.area === "intl") expect(stop.zone).toBe("intl");
    }
    for (const stop of campus.landmarks) {
      if (["lake", "faculty-residence"].includes(stop.id)) {
        expect(stop.zone).toBe("north");
      }
      if (
        [
          "dining",
          "clinic",
          "hall-2",
          "hall-3",
          "campus-supermarket",
          "zhongshan-gate",
        ].includes(stop.id)
      ) {
        expect(stop.zone).toBe("services");
      }
      if (stop.id === "changhong-boya") expect(stop.zone).toBe("boya");
      if (stop.id === "residences" || stop.parent === "residences") {
        expect(stop.zone).toBe("residences");
      }
      if (
        ["yucui", "science", "music"].includes(stop.id)
      ) {
        expect(stop.zone).toBe("hill");
      }
    }
    const scenes = campus.landmarks.filter((v) =>
      [
        "academy",
        "bi-garden",
        "spring-fruit",
        "zhuguang",
        "yiqi",
        "changhong-boya",
        "lake",
        "centenary",
      ].includes(v.id)
    );
    expect(new Set(scenes.map((v) => v.url)).size).toBe(8);
    for (const scene of scenes) {
      expect(scene.perspective || scene.closeup?.perspective).toBe(true);
    }
    expect(
      campus.landmarks.filter((v) => v.zone === "centenary").map((v) => v.id),
    ).toEqual(["library", "centenary"]);
    const garden = campus.landmarks.filter((v) => v.zone === "garden");
    expect(garden.map((v) => v.id)).toEqual([
      "academy",
      "centenary-roots",
      "li-duanfen",
      "pavilion",
      "yongxin",
    ]);
    for (const stop of garden.slice(1)) {
      expect(stop.parent).toBe("academy");
      expect(stop.perspective).toBe(true);
      expect(stop.url).toBe(garden[0].url);
    }
    const bridge = campus.landmarks.findIndex(({ id }) => id === "skybridge");
    const route = campus.landmarks.slice(bridge - 1, bridge + 2);
    expect(route.map(({ id }) => id)).toEqual([
      "courts",
      "skybridge",
      "senxun",
    ]);
    expect(
      route.every(({ zone, area }) => zone === "courts" && area === "study"),
    ).toBe(true);
    expect(route[1].perspective).toBe(true);
    const entrances = campus.landmarks.filter((item) => item.gate);
    expect(entrances.map((item) => item.id)).toEqual(["international"]);
    const [{ gate, zone }] = entrances;
    expect(zone).toBe("intl");
    expect(gate.label).toBe(campus === en ? "Entrance" : "看门廊");
    expect(gate.description).toContain(
      "International Department of Guiyang No.1 High School",
    );
    expect(gate.description).toContain("贵阳一中国际部");
    const dining = campus.landmarks.find(
      (item) => item.id === "international-dining",
    );
    expect(dining.zone).toBe(zone);
    expect(dining.closeup.label).toBe(
      campus === en ? "Hall 6 stairs" : "六食堂外梯",
    );
    for (const pose of [gate, dining.closeup]) {
      expect(pose.perspective).toBe(true);
      expect(pose.pinClearance).toHaveLength(4);
    }
    const yards = campus.landmarks.filter((item) => item.yard);
    expect(yards.map((item) => item.id)).toEqual([
      "dezhong",
      "courts",
      "senxun",
    ]);
    for (const { yard, zone } of yards) {
      expect(zone).toBe("courts");
      expect(yard.perspective).toBe(true);
      expect(yard.label).toBe(campus === en ? "See courts" : "看球场");
    }
    expect(
      campus.landmarks.filter((item) => item.closeup).map((item) => item.id),
    ).toEqual([
      "lake",
      "dining",
      "history",
      "clinic",
      "faculty-residence",
      "changhong-boya",
      "campus-supermarket",
      "dorm-4",
      "sport",
      "west",
      "west-flags",
      "west-football",
      "entrance",
      "admin",
      "dezhong",
      "courts",
      "senxun",
      "yucui",
      "science",
      "music",
      "academy",
      "library",
      "spring-fruit",
      "plaza-flags",
      "yiqun-model",
      "li-duanfen",
      "east",
      "basketball",
      "international",
      "international-dining",
      "intl-services",
    ]);
    expect(
      [...new Set(campus.landmarks.map(({ zone }) => zone))].sort(),
    ).toEqual(zones);
    expect(
      campus.areas.map(
        ({ id }) => campus.landmarks.filter((stop) => stop.area === id).length,
      ),
    ).toEqual([23, 8, 35, 6, 9]);
    for (const { anchor, summary, pose } of campus.areas) {
      expect(
        [...pose.target, ...pose.offset, pose.span, pose.minHeight].every(
          Number.isFinite,
        ),
      ).toBe(true);
      expect(pose.minHeight).toBeGreaterThan(0);
      expect(anchor).toHaveLength(3);
      expect(anchor.every(Number.isFinite)).toBe(true);
      expect(summary.trim()).not.toBe("");
    }
    for (const stop of campus.landmarks) {
      expect(stop.anchor).toHaveLength(3);
      expect(stop.anchor.every(Number.isFinite)).toBe(true);
      expect(stop.url).toBe(path(`/campus-preview/guiyang-${stop.zone}.glb`));
      for (
        const { target, offset, span } of [
          stop,
          stop.closeup,
          stop.yard,
          stop.gate,
        ].filter(Boolean)
      ) {
        expect([...target, ...offset, span].every(Number.isFinite)).toBe(true);
        expect(span).toBeGreaterThan(0);
      }
    }
  }
  for (
    const [
      i,
      { label, description, closeup, yard, gate, pinLabel, ...view },
    ] of en.landmarks.entries()
  ) {
    const {
      label: translated,
      description: text,
      closeup: detail,
      yard: court,
      gate: entrance,
      pinLabel: caption,
      ...localizedView
    } = zh.landmarks[i];
    if (pinLabel) expect(caption).not.toBe(pinLabel);
    if (gate) {
      expect(entrance).toEqual({
        ...gate,
        label: "看门廊",
        title: "国际部入口连廊",
        description: expect.any(String),
      });
    }
    if (yard) expect(court).toEqual({ ...yard, label: "看球场" });
    if (closeup) {
      expect(detail).toEqual({ ...closeup, label: expect.any(String) });
      expect(detail.label).not.toBe(closeup.label);
    }
    expect(localizedView).toEqual(view);
    expect(translated).not.toBe(label);
    expect(text).not.toBe(description);
  }
});

const campuses = [
  ["guiyang", zones],
  ["xingtan", oldZones],
];
const fixture = (prefix, name) =>
  new URL(`../public/campus-preview/${prefix}-${name}`, import.meta.url);

await MeshoptDecoder.ready;

const budgets = JSON.parse(
  readFileSync(
    new URL("./model-budgets.json", import.meta.url),
    "utf8",
  ),
);

function readModel(prefix, name) {
  const budget = name === "yizhong" ? budgets.overview : budgets.detail;
  const glb = readFileSync(fixture(prefix, `${name}.glb`));
  expect(glb.byteLength).toBeLessThanOrEqual(budgets.transferKiB * 1024);
  expect(glb.toString("ascii", 0, 4)).toBe("glTF");
  expect(glb.readUInt32LE(4)).toBe(2);
  expect(glb.readUInt32LE(8)).toBe(glb.byteLength);
  const jsonEnd = 20 + glb.readUInt32LE(12);
  const model = JSON.parse(glb.toString("utf8", 20, jsonEnd));
  const extension = "EXT_meshopt_compression";
  const bin = glb.subarray(jsonEnd + 8);
  expect(model.extensionsUsed).toContain(extension);
  expect(model.extensionsRequired).toContain(extension);
  expect(model.buffers).toHaveLength(2);
  for (const buffer of model.buffers) expect(buffer).not.toHaveProperty("uri");
  expect(model.buffers[0].byteLength).toBe(bin.length);
  expect(model.buffers[1].extensions[extension].fallback).toBe(true);
  expect(model.buffers[1].byteLength).toBeLessThanOrEqual(
    budget.sizeKiB * 1024,
  );
  for (const view of model.bufferViews) {
    const bufferSize = model.buffers[view.buffer].byteLength;
    expect(view.byteOffset + view.byteLength).toBeLessThanOrEqual(bufferSize);
    if (!view.target) {
      expect(view.buffer).toBe(0); // The camera tracks remain readable without decompression.
      continue;
    }
    expect(view.buffer).toBe(1);
    const encoded = view.extensions[extension];
    const { byteOffset, byteLength, byteStride, count, mode } = encoded;
    expect(encoded.buffer).toBe(0);
    expect(byteOffset + byteLength).toBeLessThanOrEqual(bin.length);
    expect(byteStride * count).toBe(view.byteLength);
    expect(mode).toBe(view.target === 34963 ? "TRIANGLES" : "ATTRIBUTES");
    const bytes = bin.subarray(byteOffset, byteOffset + byteLength);
    MeshoptDecoder.decodeGltfBuffer(
      new Uint8Array(view.byteLength),
      count,
      byteStride,
      bytes,
      mode,
    );
  }
  expect(model.images ?? []).toHaveLength(0);
  const primitives = model.meshes.flatMap((mesh) => mesh.primitives);
  expect(primitives.length).toBeGreaterThan(0);
  expect(primitives.length).toBeLessThanOrEqual(budget.primitives);
  expect(
    primitives.reduce((n, p) => {
      expect(p.mode ?? 4).toBe(4);
      return n + model.accessors[p.indices].count / 3;
    }, 0),
  ).toBeLessThanOrEqual(budget.triangles);
  return { model, glb, jsonEnd };
}

for (const [prefix, details] of campuses) {
  Deno.test.each(details)(
    `${prefix} %s detail replaces its overview group within budget`,
    (zone) => {
      const { model } = readModel(prefix, zone);
      const groups = [`detail_${zone}`];
      // The tour keeps the bicycles parked. The game replaces them with playable vehicles.
      if (prefix === "guiyang" && zone === "plaza") {
        groups.push(
          "tour_bikes",
          "brass_motto",
          "fittings_palms",
          "fittings_signs",
          "tabletop",
        );
      }
      if (prefix === "guiyang" && zone === "history") {
        groups.push("brass_history", "bronze_base");
      }
      expect(model.nodes.map((node) => node.name)).toEqual(groups);
    },
  );
}

Deno.test.each(campuses)(
  "%s keeps the authored hero camera and fits scene budgets",
  (prefix, details) => {
    const { model, glb, jsonEnd } = readModel(prefix, "yizhong");
    const poster = readFileSync(fixture(prefix, "yizhong.webp"));
    expect(poster.toString("ascii", 0, 4)).toBe("RIFF");
    expect(poster.toString("ascii", 8, 12)).toBe("WEBP");
    expect(poster.readUInt32LE(4) + 8).toBe(poster.byteLength);
    const initial = glb.byteLength + poster.byteLength;
    expect(initial).toBeLessThanOrEqual(2 * 1024 * 1024);
    expect(poster.byteLength).toBeLessThanOrEqual(160 * 1024);
    expect(
      details.reduce(
        (bytes, zone) => bytes + statSync(fixture(prefix, `${zone}.glb`)).size,
        initial,
      ),
    ).toBeLessThanOrEqual(8 * 1024 * 1024);
    const groups = model.nodes.filter(({ name }) => name.startsWith("zone_"));
    expect(groups.map(({ name }) => name.slice(5)).sort()).toEqual(details);
    const hero = model.nodes.find((node) => node.name === "Hero_Camera");
    expect(model.cameras[hero.camera].type).toBe("orthographic");
    const clip = model.animations.find(
      (animation) => animation.name === "Hero_Orbit_4s",
    );
    const channelValues = (channel, width) => {
      const sampler = clip.samplers[channel.sampler];
      expect(model.accessors[sampler.input].max).toEqual([4]);
      expect(model.nodes[channel.target.node]).toBe(hero);
      const accessor = model.accessors[sampler.output];
      const start = jsonEnd + 8 +
        model.bufferViews[accessor.bufferView].byteOffset;
      return (key) =>
        Array.from(
          { length: width },
          (_, i) => glb.readFloatLE(start + 4 * (key * width + i)),
        );
    };
    for (const channel of clip.channels) {
      const sample = channelValues(
        channel,
        channel.target.path === "rotation" ? 4 : 3,
      );
      const sampler = clip.samplers[channel.sampler];
      const last = model.accessors[sampler.output].count - 1;
      expect(sample(0)).toEqual(sample(last));
      expect(sample(Math.floor(last / 2))).not.toEqual(sample(0));
    }
  },
);

Deno.test("only international residences use labels 10 and 11", () => {
  const campus = guiyangCampus("zh", (url) => url);
  const addresses = new Map(
    campus.landmarks.filter((v) => v.dorms).map((v) => [v.id, v.dorms]),
  );
  expect([...addresses.keys()]).toEqual(["residences", "international-life"]);
  const west = addresses.get("residences");
  const east = addresses.get("international-life");
  expect(west.map(([n]) => n)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9]);
  expect(west.some(([, x, , z]) => x === 340 && z === -16)).toBe(false);
  expect(east.map(([n]) => n)).toEqual([10, 11]);
  expect(east[1][3]).toBeLessThan(east[0][3]);
  expect(
    new Set([...west, ...east].map(([, x, , z]) => [x, z].join(","))).size,
  ).toBe(11);
});
