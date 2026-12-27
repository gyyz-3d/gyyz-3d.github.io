import { expect } from "@std/expect";
import { buildSearchIndex, searchCampus } from "../src/scenes/campus-search";
import { guiyangCampus } from "../src/scenes/guiyang-campus";

const views = (locale) => guiyangCampus(locale, (path) => path).landmarks;
const zh = views("zh");
const en = views("en");
// Alternate language data can arrive in a different order.
const chinese = buildSearchIndex(zh, [...en].reverse());
const english = buildSearchIndex(en, [...zh].reverse());
const ids = (query, index = chinese) =>
  searchCampus(index, query).map(({ id }) => id);

Deno.test("all destinations have search terms, localized labels and ID-linked translations", () => {
  for (
    const [index, local, other] of [
      [chinese, zh, en],
      [english, en, zh],
    ]
  ) {
    expect(ids("  ", index)).toEqual(local.map(({ id }) => id));
    for (const { label, id, parent, area, aliases } of index) {
      expect(aliases.length).toBeGreaterThan(0);
      const view = local.find((item) => item.id === id);
      expect(label).toBe(view.label);
      expect(area).toBe(view.area);
      expect(parent).toBe(local.find((item) => item.id === view.parent)?.label);
      expect(ids(other.find((item) => item.id === id).label, index)[0]).toBe(
        id,
      );
      expect(ids(label, index)[0]).toBe(id);
    }
  }
});

Deno.test.each([
  ["  G11 · QIYI ", "courts"],
  ["yucuishan", "yucui"],
  ["山径", "yucui"],
  ["Science & Arts", "science"],
  ["高一·森璕楼", "senxun"],
  ["dé zhōng lóu", "dezhong"],
  ["ＤＺＬ", "dezhong"],
  ["中心广场", "entrance"],
  ["Central Square", "entrance"],
  ["ZHONG-XIN GUANG CHANG", "entrance"],
  ["zxgc", "entrance"],
  ["zhong xin guang chang qi tai", "plaza-flags"],
  ["Central Square flag platform", "plaza-flags"],
  ["nan ming men", "nanming"],
  ["jsss", "faculty-residence"],
  ["教师公寓", "faculty-residence"],
  ["tsg", "library"],
  ["医务室", "clinic"],
  ["administration", "admin"],
  ["三号门", "mofan"],
  ["gate 5", "shiyuan-gate"],
  ["2号食堂", "hall-2"],
  ["第 三 食 堂", "hall-3"],
  ["canteen 3", "hall-3"],
  ["三号门超市", "campus-supermarket"],
  ["校园超市", "campus-supermarket"],
  ["gate 3 shop", "campus-supermarket"],
  ["长虹博雅", "changhong-boya"],
  ["changhongboya", "changhong-boya"],
  ["第四学生宿舍", "dorm-4"],
  ["第六食堂", "hall-6"],
  ["bainianzhijiao", "centenary"],
  ["百年之根", "centenary-roots"],
  ["bainianzhigen", "centenary-roots"],
  ["苾园", "bi-garden"],
  ["芯园桃李", "bi-garden"],
  ["苾园月门", "bi-garden"],
  ["biyuantaoli", "bi-garden"],
  ["zhuguangzaoying", "zhuguang"],
  ["逸栖亭", "yiqi"],
  ["yi qi xiao yue", "yiqi"],
  ["丫丫湖", "lake"],
  ["biyuan", "bi-garden"],
  ["moon gate", "bi-garden"],
  ["教学楼内庭", "courts"],
  ["学生公寓", "residences"],
  ["南中庭", "international"],
  ["国际部", "intl-gate"],
  ["南楼实验室", "qiyi-lab"],
  ["德忠楼北楼架空层", "dezhong-arcade"],
  ["senxunlouzhonglouzixishi", "senxun-study"],
  ["yu mao qiu chang", "badminton"],
  ["yuan ti yu guan", "gym"],
  ["校史馆", "library"],
  ["东区阅览室", "east-extension"],
  ["dinosaur sculpture", "lakeside-sculpture"],
  ["校园沙盘", "yiqun-model"],
  ["heart sculpture", "yongxin"],
  ["西侧车棚", "west-bike-shed"],
  ["east bike shed", "east-bike-shed"],
  ["科技楼", "science"],
  ["学生超市", "campus-supermarket"],
  ["空中连廊", "skybridge"],
  ["li duanfen", "li-duanfen"],
  ["李端棻铜像", "li-duanfen"],
  ["体育馆", "gym"],
  ["体育馆与大夏体育馆", "sport"],
  ["国际部门廊", "intl-gate"],
  ["国际部超市", "intl-services"],
  ["洗衣房", "intl-services"],
  ["waijiaolou", "intl-services"],
  ["laundry", "intl-services"],
])("bilingual lookup for %s prioritizes %s", (query, id) => {
  expect(ids(query)[0]).toBe(id);
  expect(ids(query, english)).toEqual(ids(query));
});

Deno.test("numbered buildings require whole numbers, even in aliases", () => {
  for (const q of ["１栋", "一栋", "宿舍1", "1号楼", "Residence 1", "dorm-1"]) {
    expect(ids(q)).toEqual(["dorm-1"]);
  }
  for (let i = 1; i <= 11; i++) {
    expect(ids(i + "栋")).toEqual(["dorm-" + i]);
  }
});

Deno.test("aliases never duplicate destinations and equal matches keep tour order", () => {
  for (const term of ["校旗", "xiaoqi", "school flag"]) {
    for (const index of [chinese, english]) {
      expect(ids(term, index)).toEqual(["west-flags", "plaza-flags"]);
    }
  }
  expect(ids("soccer")).toEqual(["west-football", "east-football"]);
  expect(ids("足球场")).toEqual(["west-football", "east-football"]);
  expect(ids("图书馆")).toEqual(["library"]);
  expect(ids("无此地标")).toEqual([]);
  expect(ids("---")).toEqual([]);
});

Deno.test("the Eight Views resolve to eight distinct, bilingual destinations", () => {
  for (const term of ["翠山八景", "cuishanbajing", "Eight Views"]) {
    for (const index of [chinese, english]) {
      expect(ids(term, index)).toEqual([
        "lake",
        "changhong-boya",
        "academy",
        "spring-fruit",
        "bi-garden",
        "centenary",
        "zhuguang",
        "yiqi",
      ]);
    }
  }
});
