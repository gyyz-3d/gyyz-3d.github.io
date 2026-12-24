// Separate syllables so full spellings and initials stay in sync. Extra terms
// are maintained by destination ID and never create additional destinations.
const terms: Record<string, string[]> = {
  "yizhong-bridge": [
    "yi zhong qiao",
    "蟾宫桥",
    "chan gong qiao",
    "changong bridge",
  ],
  "bridge-deck": ["qiao shang wang xiao men", "桥面", "qiao mian"],
  "old-gate": [
    "lao xiao men",
    "正门",
    "zheng men",
    "杏坛巷",
    "xing tan xiang",
    "xingtan lane",
    "貴陽第一中學",
    "贵阳第一中学",
    "校名",
    "gate plaques",
  ],
  "ribbon-block": ["lin he zhe lou", "折面楼", "zhe mian lou"],
  promenade: ["bin he bu dao", "南明河", "nan ming he", "nanming river"],
  "old-main": [
    "lao xiao zhu lou",
    "主楼",
    "zhu lou",
    "校训",
    "xiao xun",
    "办公楼",
    "ban gong lou",
    "office building",
    "旗杆",
    "qi gan",
  ],
  "old-fountain": ["chun hua qiu shi", "喷泉", "pen quan", "fountain"],
  "old-fruit": ["shi liu diao su", "石榴", "shi liu"],
  "right-wing": ["zhu lou you yi", "右翼", "you yi"],
  "left-wing": ["zhu lou zuo yi", "左翼", "zuo yi"],
  "square-block": [
    "fang chuang lou",
    "天井",
    "tian jing",
    "lightwell",
    "主楼背面",
  ],
  "old-track": [
    "hong pao dao",
    "操场",
    "cao chang",
    "田径场",
    "tian jing chang",
  ],
  "old-pitch": ["zu qiu chang", "soccer"],
  "tree-walk": ["lin yin lu", "林荫道", "lin yin dao"],
  "old-gym": ["yi zhong ti yu guan", "ti yu guan"],
  "old-courts": ["lan qiu chang"],
  "old-pool": ["lu tian you yong chi", "you yong chi", "swimming pool"],
  entrance: ["zhong xin guang chang", "喷泉", "pen quan", "fountain"],
  admin: [
    "yi qun lou",
    "行政楼",
    "xing zheng lou",
    "行政办公楼",
    "administration",
  ],
  dezhong: [
    "gao san zu tuan de zhong lou",
    "gao san de zhong lou",
    "高三",
    "德忠楼",
  ],
  courts: ["gao er zu tuan qi yi lou", "gao er qi yi lou", "高二", "其毅楼"],
  senxun: [
    "gao yi zu tuan sen xun lou",
    "gao yi sen xun lou",
    "高一",
    "森璕楼",
  ],
  skybridge: ["bo li lian lang", "天桥", "tian qiao", "skybridge"],
  yucui: ["yu cui shan", "后山", "山径", "forest trail"],
  science: [
    "ke ji yi shu guan",
    "科技馆",
    "ke ji guan",
    "科艺馆",
    "ke yi guan",
    "science and arts center",
  ],
  music: ["yin yue ting", "music hall"],
  academy: ["zheng ben shu yuan"],
  library: ["tu shu guan"],
  international: ["guo ji bu nei yuan", "国际部", "international department"],
  "international-dining": [
    "wu liu shi tang",
    "国际部食堂",
    "guo ji bu shi tang",
  ],
  "intl-services": [
    "wai jiao lou",
    "国际部超市",
    "guo ji bu chao shi",
    "国际部洗衣区",
    "xi yi qu",
    "洗衣房",
    "xi yi fang",
    "窄弧楼",
    "supermarket",
    "foreign teachers",
  ],
  "international-life": ["guo ji bu su she", "international dorms"],
  east: ["xiao tian jing chang", "小操场", "xiao cao chang"],
  basketball: ["lan qiu chang"],
  "south-courts": ["wang qiu chang"],
  "faculty-residence": [
    "jiao shi su she",
    "教师公寓",
    "jiao shi gong yu",
    "teachers dormitory",
    "staff housing",
  ],
  lake: ["ya ya hu", "ya ya hu guang", "丫丫湖", "Yaya Lake"],
  zhuguang: ["zhu guang zao ying", "樱花", "ying hua", "cherry blossoms"],
  yiqi: ["yi qi xiao yue", "yi qi ting", "逸栖亭", "yi xi xiao yue"],
  "changhong-boya": [
    "chang hong bo ya",
    "博雅长廊",
    "石柱长廊",
    "坐像",
    "pergola",
    "seated statue",
  ],
  "campus-supermarket": [
    "xiao yuan chao shi",
    "贵阳一中校园超市",
    "三号门超市",
    "3号门超市",
    "校史墙对面",
    "gate 3 shop",
    "campus store",
  ],
  residences: ["xue sheng su she", "宿舍区", "dorms", "dormitories"],
  dining: ["xue sheng shi tang", "canteen", "cafeteria"],
  sport: ["ti yu guan yu da xia ti yu guan"],
  west: ["da tian jing chang", "大操场", "da cao chang"],
  history: ["xiao shi qiang yu mo fan men"],
  nanming: ["nan ming men", "正门", "zheng men", "main gate"],
  "spring-fruit": ["chun hua qiu shi", "雕塑", "diao su"],
  "bi-garden": [
    "bi yuan",
    "bi yuan tao li",
    "bi yuan yue men",
    "苾园月门",
    "月洞门",
    "Bi Garden moon gate",
    "moon gate",
  ],
  "centenary-roots": ["bai nian zhi gen", "题名石", "centenary roots"],
  "li-duanfen": [
    "li duan fen",
    "li duan fen diao xiang",
    "李端棻铜像",
    "bronze bust",
  ],
  pavilion: ["fang ting"],
  centenary: ["bai nian zhi jiao"],
  clinic: [
    "yi liao zhan",
    "医务室",
    "yi wu shi",
    "校医院",
    "xiao yi yuan",
    "infirmary",
  ],
  "intl-gate": [
    "guo ji bu men lang",
    "国际部门廊",
    "guo ji bu ru kou lian lang",
  ],
  "history-wall": ["xiao shi qiang"],
  mofan: ["mo fan men"],
  "daxia-gym": ["da xia ti yu guan"],
  pool: ["you yong guan", "游泳池", "you yong chi"],
  gym: ["ti yu guan"],
  "west-flags": [
    "da tian jing chang qi gan",
    "西场旗杆",
    "xi chang qi gan",
    "西场校旗",
    "校旗",
    "xiao qi",
    "school flag",
  ],
  "plaza-flags": [
    "zhong xin guang chang qi tai",
    "广场旗杆",
    "广场校旗",
    "校旗",
    "xiao qi",
    "school flag",
    "guang chang qi gan",
  ],
  "east-football": [
    "xiao tian jing chang zu qiu chang",
    "东足球场",
    "dong zu qiu chang",
    "soccer",
  ],
  "west-football": [
    "da tian jing chang zu qiu chang",
    "西足球场",
    "xi zu qiu chang",
    "soccer",
  ],
  "daxia-gate": ["da xia men"],
  "zhongshan-gate": ["zhong shan men"],
  "shiyuan-gate": ["shi yuan men"],
};

const numbers = [
  ["一", "yi"],
  ["二", "er"],
  ["三", "san"],
  ["四", "si"],
  ["五", "wu"],
  ["六", "liu"],
  ["七", "qi"],
  ["八", "ba"],
  ["九", "jiu"],
  ["十", "shi"],
  ["十一", "shi yi"],
];
const gates = [
  "nanming",
  "daxia-gate",
  "mofan",
  "zhongshan-gate",
  "shiyuan-gate",
];
numbers.forEach(([han, py], i) => {
  const n = i + 1;
  if (gates[i]) {
    terms[gates[i]].push(
      `${n}号门`,
      `${han}号门`,
      `${py} hao men`,
      `gate ${n}`,
    );
  }
  if ([2, 3, 5, 6].includes(n)) {
    terms[`hall-${n}`] = [
      `${py} shi tang`,
      `di ${py} shi tang`,
      `${han}食堂`,
      `第${han}食堂`,
      `${n}食堂`,
      `${n}号食堂`,
      `dining hall ${n}`,
      `canteen ${n}`,
    ];
  }
  terms[`dorm-${n}`] = [
    `${py} dong`,
    `${py} hao lou`,
    `su she ${py} dong`,
    `su she ${n} dong`,
    `第${han}学生宿舍`,
    `${han}栋`,
    `${han}号楼`,
    `${n}栋`,
    `${n}号楼`,
    `${n}号宿舍`,
    `宿舍${n}`,
    `dorm ${n}`,
    `residence ${n}`,
  ];
});

for (
  const id of [
    "academy",
    "bi-garden",
    "spring-fruit",
    "zhuguang",
    "yiqi",
    "changhong-boya",
    "lake",
    "centenary",
  ]
) {
  terms[id].push("翠山八景", "cui shan ba jing", "Eight Views of Cuishan");
}

type Name = {
  id: string;
  label: string;
  pinLabel?: string;
  parent?: string;
  area: string;
};

function normalize(value: string) {
  return value
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^\p{Letter}\p{Number}]/gu, "");
}

export function buildSearchIndex(
  views: readonly Name[],
  alternate: readonly Pick<Name, "id" | "label" | "pinLabel">[],
) {
  const translations = new Map(alternate.map((view) => [view.id, view]));
  const labels = new Map(views.map((view) => [view.id, view.label]));
  return views.map(({ id, label, pinLabel, parent, area }) => {
    const other = translations.get(id);
    const names = [label, other?.label, pinLabel, other?.pinLabel];
    const aliases = terms[id] ?? [];
    const initials = aliases
      .filter((term) => /^[a-z]+( [a-z]+)+$/.test(term))
      .map((term) =>
        term
          .split(" ")
          .map((word) => word[0])
          .join("")
      );
    return {
      id,
      label,
      area,
      parent: parent ? labels.get(parent) : undefined,
      names: names.flatMap((name) => (name ? [normalize(name)] : [])),
      aliases: [...aliases.map(normalize), ...initials],
    };
  });
}

// Match quality first, then prefer the actual label over an alias. Stable
// sorting keeps tied results in tour order, even when two stops share initials.
export function searchCampus(
  index: ReturnType<typeof buildSearchIndex>,
  query: string,
) {
  const key = normalize(query);
  if (!key) return query.trim() ? [] : index;
  // Keep 1栋, 一栋 and Residence 1 distinct from residences 10 and 11.
  const digit = /[0-9一二三四五六七八九十]/;
  function score(terms: string[], priority: number) {
    let best = Infinity;
    for (const term of terms) {
      const position = term.indexOf(key);
      if (position < 0) continue;
      if (digit.test(key[0]) && digit.test(term[position - 1])) continue;
      if (
        digit.test(key[key.length - 1]) &&
        digit.test(term[position + key.length])
      ) {
        continue;
      }
      const quality = term === key ? 0 : position === 0 ? 2 : 4;
      best = Math.min(best, quality + priority);
    }
    return best;
  }
  return index
    .map((item) => ({
      item,
      score: Math.min(score(item.names, 0), score(item.aliases, 1)),
    }))
    .filter((hit) => Number.isFinite(hit.score))
    .sort((a, b) => a.score - b.score)
    .map(({ item }) => item);
}
