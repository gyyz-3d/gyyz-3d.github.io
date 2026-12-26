import { expect } from "@std/expect";
import { fragment, gameAddress, readView } from "../src/scenes/campus-address";
import { guiyangCampus } from "../src/scenes/guiyang-campus";

const zh = guiyangCampus("zh", String);
const en = guiyangCampus("en", String);

Deno.test("shared addresses round trip across locales and distinct areas using the same model", () => {
  const original =
    "lake residences dining history sport west entrance admin dezhong courts skybridge senxun science music academy library east basketball south-courts international international-dining international-life";
  const standalone = [
    "yucui",
    "zhuguang",
    "yiqi",
    "intl-services",
    "faculty-residence",
    "clinic",
    "changhong-boya",
    "campus-supermarket",
    "zhongshan-gate",
    "shiyuan-gate",
    "daxia-gate",
  ];
  const roots = zh.landmarks.filter((v) => !v.parent).map((v) => v.id);
  expect(roots.filter((id) => !standalone.includes(id))).toEqual(
    original.split(" "),
  );
  for (const id of standalone) expect(roots).toContain(id);
  const presets = ["overview", ...zh.areas.map((a) => "area-" + a.id)];
  for (const v of zh.landmarks) {
    presets.push(v.id);
    if (v.parent) {
      const parent = zh.landmarks.find((p) => p.id === v.parent);
      expect(parent.area).toBe(v.area);
      if (v.id === "bi-garden" || v.id === "spring-fruit") {
        expect(parent.url).not.toBe(v.url);
        expect(v.zone).toBe(v.id);
      } else expect(parent.url).toBe(v.url);
      expect(parent.parent).toBeUndefined();
    }
  }
  for (const view of presets) {
    expect(readView(fragment(view), zh)).toBe(view);
    expect(readView(fragment(view), en)).toBe(view);
  }
  for (
    const hash of [
      "#zone=plaza",
      "#landmark=%xx",
      "#zone=life&landmark=lake",
      "#landmark=",
      "#foo",
    ]
  ) {
    expect(readView(hash, zh)).toBe("overview");
  }
});

Deno.test("game links only target the four published Guanshanhu stops", () => {
  const pilots = ["entrance", "nanming", "library", "lake"];
  for (const [lang, campus] of [["zh", zh], ["en", en]]) {
    const linked = campus.landmarks.filter(({ id }) =>
      gameAddress(campus, lang, id)
    );
    expect(linked.map((l) => l.id).sort()).toEqual([...pilots].sort());
    for (const id of pilots) {
      expect(gameAddress(campus, lang, id)).toBe(
        `/game/?lang=${lang}#landmark=${id}`,
      );
      expect(gameAddress({ ...campus, id: "old" }, lang, id)).toBeUndefined();
    }
    for (const id of ["overview", "area-study", "library&next=foo"]) {
      expect(gameAddress(campus, lang, id)).toBeUndefined();
    }
  }
});
