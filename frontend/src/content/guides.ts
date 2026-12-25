import { cuishanViews } from "./cuishan";

export const cuishanGuide = {
  slug: "cuishan",
  photos: cuishanViews,
  stops: cuishanViews,
  old: false,
  zh: {
    title: "翠山八景",
    intro:
      "正本书院旁的石刻是 2021 届毕业生送给母校的礼物。校园鸟瞰图上方，八幅小景一字排开。循着景名，从书院的红栏一路看到丫丫湖畔。",
  },
  en: {
    title: "Eight Views of Cuishan",
    searchTitle: "Eight Views of Cuishan",
    searchDescription:
      "Explore eight scenes on the Guanshanhu campus of Guiyang No. 1 High School in 3D, from Zhengben Academy to Yaya Lake.",
    intro:
      "Eight scenes line the top of a stone engraving given to the school by the Class of 2021. Find them across Guanshanhu, from the red railings of Zhengben Academy to the shores of Yaya Lake.",
  },
};

export const guides = [
  cuishanGuide,
  {
    slug: "nanming-lake",
    photos: ["nanming", "lake"],
    stops: ["nanming", "entrance", "admin", "lake"],
    old: false,
    zh: {
      title: "从南明门到丫丫湖",
      intro:
        "先在南明门认一认校名，再把视线移向广场和逸群楼。最后跳到毓翠山脚，找找湖岸的恐龙雕塑。",
    },
    en: {
      title: "From Nanming Gate to Yaya Lake",
      searchTitle: "Nanming Gate to Yaya Lake",
      intro:
        "Find the school name at the gate, then look across the plaza to Yiqun Building. Jump to the foot of Yucui Hill and look for the dinosaur by the water.",
    },
  },
  {
    slug: "campus-landmarks",
    photos: ["dezhong", "library"],
    stops: ["dezhong", "courts", "senxun", "library", "west", "dining"],
    old: false,
    zh: {
      title: "教学楼与校园生活",
      intro:
        "在模型里，高一、高二、高三组团分别对应森璕楼、其毅楼、德忠楼。按楼名找教室，再看看图书馆、田径场和食堂各在校园哪一侧。",
    },
    en: {
      title: "Classrooms and campus life",
      searchTitle: "Campus Life · Guiyang No. 1",
      intro:
        "The model groups the three grades around Senxun, Qiyi and Dezhong buildings. Find each one, then locate the library, athletics field and dining hall.",
    },
  },
  {
    slug: "xingtan-memory",
    photos: ["yizhong-bridge", "old-main"],
    stops: ["yizhong-bridge", "bridge-deck", "old-gate", "old-main"],
    old: true,
    zh: {
      title: "过一中桥，回到杏坛巷",
      intro:
        "过一中桥，抬头看门檐下的六块校名字牌。穿过铁门，沿林荫路到主楼前读校训。漫游依据老照片和航拍影像推测复原约 2005 年的校园，建筑尺度与遮挡处的细节仍待核实。",
    },
    en: {
      title: "Across the bridge to Xingtan Lane",
      searchTitle: "Yizhong Bridge to Xingtan Lane",
      searchDescription:
        "Cross the Nanming River to explore the old gate and main building of Guiyang No. 1 High School in a photo-based reconstruction of Xingtan Lane around 2005.",
      intro:
        "Cross the bridge and look up at the six plaques under the canopy. Follow the tree-lined walk to the motto on the main building. This reconstruction of the campus around 2005 draws on photographs and aerial footage. Dimensions and obscured details remain approximate.",
    },
  },
  {
    slug: "spring-fruit",
    photos: ["spring-fruit", "old-fountain"],
    stops: ["spring-fruit", "old-fountain", "old-fruit"],
    old: null,
    zh: {
      title: "两座校园的「春华秋实」",
      intro:
        "在观山湖校区看喷泉旁的红桥，再回到老校区主楼前，细看菱形水池中的石榴。两组画面展示各自的环境，不能据此判断雕塑是否迁移。",
    },
    en: {
      title: "Spring blossoms, autumn fruit",
      searchTitle: "Spring Blossoms, Autumn Fruit",
      searchDescription:
        "Compare the pomegranate sculptures and fountains at the Guanshanhu and Xingtan Lane campuses of Guiyang No. 1 High School.",
      intro:
        "Compare the red bridge beside the Guanshanhu fountain with the diamond-shaped pool by the old main building. These views show the settings of the two sculptures, without establishing whether one was moved.",
    },
  },
];
export function guideBySlug(slug: string) {
  const guide = guides.find((g) => g.slug === slug);
  if (!guide) throw new Error("Unknown guide " + slug);
  return guide;
}
