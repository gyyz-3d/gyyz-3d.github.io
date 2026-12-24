import { expect } from "@std/expect";
import { fragment, readView } from "../src/scenes/campus-address";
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
