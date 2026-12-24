import type { Locale } from "../locale";
import type { Campus } from "./guiyang-campus";
import type { CampusPose } from "./graphics";

type Point = CampusPose["target"];
type Zone = "river" | "class" | "field" | "hall";
type Stop = Campus["landmarks"][number];

function pose(
  target: Point,
  offset: Point,
  span: number,
  height = span * 0.67,
): CampusPose {
  return { target, offset, span, minHeight: height };
}

function street(
  target: Point,
  offset: Point,
  span: number,
  yawLimit = 12,
): CampusPose {
  return {
    ...pose(target, offset, span),
    perspective: true,
    yawLimit,
    maxFov: 75,
  };
}

// +z runs from the school towards the bridge. The campus was demolished, so
// keep dated evidence and the limits of each reconstruction with the view.
export function oldCampus(
  locale: Locale,
  path: (url: string) => string,
): Campus {
  const t = (zh: string, en: string) => (locale === "zh" ? zh : en);
  const asset = (name: string) => path("/campus-preview/xingtan-" + name);
  const areas = [
    {
      id: "river",
      label: t("河畔校门", "Riverside"),
      summary: t(
        "一中桥、老校门、临河折楼和滨河步道",
        "Bridge, school gate, riverside building and promenade",
      ),
      anchor: [76, 4, 198],
      pose: pose([83, 3, 205], [-73, 135, 135], 166, 115),
    },
    {
      id: "class",
      label: t("教学区", "Classrooms"),
      summary: t(
        "主楼、教学楼、春华秋实和方窗楼",
        "Main building, classroom wings, fountain and square-windowed block",
      ),
      anchor: [118, 42, 44],
      pose: pose([102, 11, 43], [12, 114, 174], 207, 111),
    },
    {
      id: "field",
      label: t("田径场", "Track"),
      summary: t(
        "跑道、足球场和树荫下的进校路",
        "Running track, football pitch and tree-lined walk",
      ),
      anchor: [44, 1, 107],
      pose: pose([59, 2, 112], [-85, 195, 26], 152, 108),
    },
    {
      id: "hall",
      label: t("体育馆区", "Gym & pool"),
      summary: t(
        "一中体育馆、篮球场与露天游泳池",
        "Gymnasium, basketball courts and outdoor pool",
      ),
      anchor: [171, 17, 97],
      pose: pose([165, 5, 101], [-105, 145, 72], 142, 99),
    },
  ] as const;
  const landmarks: Stop[] = [];
  const add = (
    zone: Zone,
    id: string,
    label: string,
    anchor: Point,
    view: CampusPose,
    description: string,
    extras?: Partial<Pick<Stop, "parent" | "closeup" | "yard">>,
  ) => {
    landmarks.push({
      id,
      label,
      anchor,
      area: zone,
      zone,
      url: asset(zone + ".glb"),
      description,
      ...view,
      ...extras,
    });
  };

  const deck = street([65, 6, 178], [-6.2, -1, 80], 59, 4);
  add(
    "river",
    "yizhong-bridge",
    t("一中桥", "Yizhong Bridge"),
    [64, 2, 235],
    { ...street([64, -1, 235], [-94, 11, -26], 98, 8), minHeight: 47 },
    t(
      "三座大拱之上还有十六个小孔。建桥前，师生靠渡船过河。",
      "Sixteen small openings sit above three main arches. A ferry once brought students and teachers across.",
    ),
    { closeup: { ...deck, label: t("走上桥面", "On the bridge") } },
  );
  add(
    "river",
    "bridge-deck",
    t("桥上望校门", "From the bridge"),
    [60, 2, 249],
    deck,
    t(
      "从桥上看去，校门偏在左手边，右侧是沿河转折的白楼。",
      "Facing the campus, look left for the gate and right for the white building following the bend.",
    ),
    { parent: "yizhong-bridge" },
  );
  add(
    "river",
    "old-gate",
    t("老校门", "School gate"),
    [57, 8.6, 181],
    { ...street([57, 6.6, 181], [-5.18, -5.1, 11.92], 23.7, 6), maxFov: 91 },
    t(
      "过一中桥向左，便是杏坛巷 1 号。抬头看，门檐下的六块黑底字牌从左到右写着“贵阳第一中学”。",
      "Turn left off the bridge to 1 Xingtan Lane. Six black plaques under the canopy spell out the school name in simplified Chinese, “贵阳第一中学”.",
    ),
    {
      closeup: {
        ...street([57, 7.1, 181], [-2.87, -5.4, 6.6], 14, 6),
        maxFov: 88,
        label: t("檐下看校名", "Gate plaques"),
      },
      yard: {
        ...street([100, 4, 117], [-57, 103, 239], 259, 12),
        label: t("鸟瞰校园", "Aerial view"),
      },
    },
  );
  add(
    "river",
    "ribbon-block",
    t("临河折楼", "Riverside building"),
    [111, 18, 170],
    pose([111, 8, 169], [-19, 25, 76], 78),
    t(
      "白墙与深色窗带沿河岸几次转折。楼名和内部用途还待核实。",
      "Dark window bands turn with the riverbank. The original name and use remain unconfirmed.",
    ),
  );
  add(
    "river",
    "promenade",
    t("滨河步道", "River walk"),
    [114, -4, 194],
    pose([117, 0, 190], [53, 21, 49], 77, 41),
    t(
      "沿桥头石阶下到低处的步道，回望拱桥与挡墙上的绿藤。",
      "Steps lead down from the bridge to the lower walk, below a curtain of vines.",
    ),
    {
      closeup: {
        ...street([79, -1.9, 210], [28, 0.3, -11], 42),
        label: t("水边看桥", "By the water"),
      },
    },
  );

  const fruit = street([118, 3.9, 78], [-1.8, 0.23, 12], 12.9, 20);
  add(
    "class",
    "old-main",
    t("老校主楼", "Main building"),
    [118, 43.2, 41],
    street([118, 19, 48], [-9, -12, 60], 92, 9),
    t(
      "六道金色拱窗下是红字校训。两侧台阶绕过银色雕塑，通向写着“办公楼”的门厅。",
      "The motto sits below six golden arches. Twin stairways flank a silver sculpture and lead up to the office entrance.",
    ),
    {
      closeup: {
        ...street([118, 25.9, 48], [-14, 0, 22], 32, 5),
        label: t("近看校训", "School motto"),
      },
      yard: {
        ...street([118, 6.6, 52], [1.5, 1.3, 10], 28, 7),
        label: t("看办公楼", "Entrance"),
      },
    },
  );
  add(
    "class",
    "old-fountain",
    t("春华秋实", "Spring Blossoms, Autumn Fruit"),
    [118, 7, 78],
    street([118, 11, 73], [-0.2, -6.2, 22], 42, 8),
    t(
      "从菱形池的一角望向主楼。石榴裂开，露出一颗颗金属籽。",
      "Look past the diamond-shaped pool to the main building. The split pomegranate reveals metal seeds.",
    ),
    { closeup: { ...fruit, label: t("近看石榴", "Pomegranate") } },
  );
  add(
    "class",
    "old-fruit",
    t("石榴雕塑", "Pomegranate sculpture"),
    [118, 5, 78],
    fruit,
    t(
      "雕塑立在层叠的托盘上。旧照里，金边和深色底座倒映在水中。",
      "The sculpture rests on tiered basins with gold rims and dark supports.",
    ),
    { parent: "old-fountain" },
  );
  add(
    "class",
    "right-wing",
    t("主楼右翼", "Right wing"),
    [157, 25, 44],
    pose([154, 13, 44], [-37, 25, 54], 63),
    t(
      "右翼的三扇高窗面向广场，尽头的低楼与体育馆相邻。",
      "Three tall bays face the plaza. The low wing extends towards the gym.",
    ),
  );
  add(
    "class",
    "left-wing",
    t("主楼左翼", "Left wing"),
    [79, 25, 44],
    pose([80, 13, 44], [18, 24, 63], 64),
    t(
      "左翼面向田径场，凸出的三开间与内凹窗墙交错。",
      "The left wing faces the track. Three projecting bays alternate with recessed windows.",
    ),
  );
  add(
    "class",
    "square-block",
    t("方窗楼", "Square-windowed block"),
    [32, 30, 38],
    pose([32, 13, 35], [32, 27, 55], 67),
    t(
      "从跑道尽头抬头看，方窗上方有成对的半圆窗。航拍中还能看到楼内的天井和主楼背后的林荫庭院。",
      "Pairs of arches top the square windows. Aerial footage shows the inner courtyard and a grove behind the main building.",
    ),
    {
      closeup: {
        ...pose([32, 14, 27.5], [27, 102, -42], 73, 56),
        label: t("俯看天井", "Lightwell"),
      },
      yard: {
        ...pose([106, 11, 26], [-80, 250, -162], 211, 131),
        label: t("看主楼背面", "Rear view"),
      },
    },
  );

  add(
    "field",
    "old-track",
    t("红跑道", "Running track"),
    [21, 6, 103],
    pose([45, 0, 110], [-90, 100, 35], 141, 85),
    t(
      "外侧直道一直延伸到校门边。跑道长度和道数按照片估算。",
      "A straight extends towards the gate. Lane count and track length are estimates.",
    ),
    {
      closeup: {
        ...street([34, 7, 70], [-11, -4, 71], 76),
        label: t("沿直道看", "Down the straight"),
      },
    },
  );
  add(
    "field",
    "old-pitch",
    t("足球场", "Football pitch"),
    [47, 0.6, 114],
    pose([45, 1, 110], [56, 82, 11], 99),
    t(
      "球门朝向教学楼和校门。草坪斑驳的色块取自老照片，场线为示意。",
      "The goals face the school and entrance. Patchy turf follows old photographs. Markings are illustrative.",
    ),
  );
  add(
    "field",
    "tree-walk",
    t("林荫路", "Tree-lined walk"),
    [87, 8, 115],
    pose([85, 4, 116], [43, 56, 45], 84),
    t(
      "从校门沿跑道旁的树荫往里走，绕过三角花坛便能看见主楼前的喷泉。",
      "Follow the trees beside the track. The path splits at a triangular garden before the fountain.",
    ),
    {
      closeup: {
        ...street([88, 4.4, 94], [-3, -1.7, 34], 43, 6),
        label: t("走进树荫", "Under the trees"),
      },
    },
  );
  add(
    "hall",
    "old-gym",
    t("一中体育馆", "Gymnasium"),
    [172, 21, 79],
    pose([171, 9, 77], [-69, 42, 58], 81),
    t(
      "体育馆于 1989 年投入使用。沿侧面长廊，可以看到高窗、竖柱和运动浮雕。",
      "The gym opened in 1989. Look for the tall windows, piers and sports relief along the gallery.",
    ),
    {
      closeup: {
        ...street([156, 10, 91.3], [-23, -2, 4], 23),
        label: t("看浮雕", "Sports relief"),
      },
      yard: {
        ...street([156, 9, 75], [-23, -3, -16], 56, 4),
        label: t("看长廊", "Gallery"),
      },
    },
  );
  add(
    "hall",
    "old-courts",
    t("篮球场", "Basketball courts"),
    [152, 2, 126],
    pose([154, 2, 126], [-18, 68, 33], 69),
    t(
      "体育馆外是绿色球场。场地边界可从鸟瞰照辨认，两块场地的划线为推测。",
      "Aerial photos show green courts outside the gym. The markings for the two courts are inferred.",
    ),
  );
  add(
    "hall",
    "old-pool",
    t("露天游泳池", "Outdoor pool"),
    [183, 1, 126],
    pose([181, 1, 125], [47, 50, 20], 57),
    t(
      "1996 年建成的游泳池紧邻河岸。条纹棚在旧照中可见，泳道和器材按常见布置示意。",
      "The riverside pool dates to 1996. The striped canopy appears in photographs. Lane ropes and fittings are illustrative.",
    ),
  );
  return {
    id: "xingtan",
    school: t("贵阳一中", "Guiyang No. 1 High School"),
    caption: t(
      "贵阳一中 · 杏坛巷老校区",
      "Guiyang No. 1 High School · Xingtan Lane",
    ),
    alt: t(
      "南明河环抱杏坛巷老校区，一中桥通往红跑道、拱窗教学楼和体育馆",
      "Yizhong Bridge leads across the Nanming River to the track, arched classrooms and gym.",
    ),
    model: asset("yizhong.glb"),
    poster: asset("yizhong.webp"),
    areas,
    landmarks,
    overview: {
      id: "overview",
      label: t("老校全景", "Old campus overview"),
      description: t(
        "约 2005 年的杏坛巷老校区，依据老照片推测复原。点击黄点，从一中桥开始漫游。",
        "Xingtan Lane around 2005, reconstructed from photographs with some details inferred. Select a yellow dot to explore.",
      ),
    },
  };
}
