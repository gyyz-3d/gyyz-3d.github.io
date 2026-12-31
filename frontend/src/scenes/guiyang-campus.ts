import type { CampusId, CampusPose, CampusView } from "./graphics";
import type { Locale } from "../locale";

type Landmark = CampusView & {
  label: string;
  anchor: CampusPose["target"];
  description: string;
  pinLabel?: string;
  closeup?: CampusPose & { label: string };
  gate?: CampusPose & { label: string; title: string; description: string };
  yard?: CampusPose & { label: string };
};

export type Campus = {
  id: CampusId;
  school: string;
  caption: string;
  alt: string;
  model: string;
  poster: string;
  overview: { id: "overview"; label: string; description: string };
  areas: readonly {
    id: string;
    label: string;
    summary: string;
    anchor: CampusPose["target"];
    pose: CampusPose;
  }[];
  landmarks: Landmark[];
};

export function guiyangCampus(
  locale: Locale,
  path: (url: string) => string,
): Campus {
  const zh = locale === "zh";
  // Regional aerial views use the base mesh. Only a landmark pin requests detail.
  // Area order also sets the keyboard and guided tour sequence.
  const areas = [
    {
      id: "life",
      label: zh ? "生活区" : "Campus life",
      summary: zh
        ? "丫丫湖光、宿舍、长虹博雅、食堂、校园超市、医疗站和模范门"
        : "Yaya Lake, residences, Changhong Boya, dining, campus supermarket, clinic and Gate 3",
      anchor: [245, 26, 84],
      pose: {
        target: [210, 9, 97],
        offset: [50, 308, 206],
        span: 338,
        minHeight: 204,
      },
    },
    {
      id: "west",
      label: zh ? "西运动区" : "West sports",
      summary: zh ? "体育馆、游泳馆和大田径场" : "Gyms, pool and main track",
      anchor: [120, 24, 400],
      pose: {
        target: [117, 8, 337],
        offset: [-470, 485, 95],
        span: 421,
        minHeight: 224,
      },
    },
    {
      id: "study",
      label: zh ? "教学文艺" : "Learning & arts",
      summary: zh
        ? "中心广场、逸群楼、三个年级组团、玻璃连廊、毓翠山、科技艺术馆、音乐厅、筑光早樱、正本书院、苾园桃李、逸栖晓月和图书馆"
        : "Central Square, Yiqun Building, three teaching courts, glass walkway, Yucui Hill, Science and Arts Centre, Concert Hall, early cherries, academy, Bi Garden, Yiqi Pavilion and library",
      anchor: [291, 19, 459],
      pose: {
        target: [333, 12, 411],
        offset: [-12, 425, 295],
        span: 342,
        minHeight: 287,
        shortHeight: 260,
      },
    },
    {
      id: "east",
      label: zh ? "东运动区" : "East sports",
      summary: zh
        ? "小田径场、篮球场、网球场和东区扩建"
        : "Track, football pitch, basketball and tennis courts, east extension",
      anchor: [561, 2, 506],
      pose: {
        target: [590, 0, 499],
        offset: [205, 330, 56],
        span: 206,
        minHeight: 168,
        shortHeight: 106,
      },
    },
    {
      id: "intl",
      label: zh ? "国际部" : "International",
      summary: zh
        ? "内院、五六食堂、外教楼和宿舍"
        : "Courtyard, dining halls, shop and residences",
      anchor: [638, 19, 303],
      pose: {
        target: [612, 11, 319],
        offset: [280, 328, 88],
        span: 215,
        minHeight: 163,
        shortHeight: 106,
      },
    },
  ] as const;
  // The names face east on the projecting stair bays of the south wings.
  const c = Math.cos(0.075),
    s = Math.sin(0.075);
  const courtPoint = (
    x: number,
    z: number,
    east: number,
    y: number,
    south: number,
  ) => [x + east * c - south * s, y, z + south * c + east * s] as const;
  const stairName = (x: number, z: number) => ({
    target: courtPoint(x, z, 31.016, 16.8, 36.48),
    label: zh ? "近看楼名" : "Read name",
    offset: [13.3, -1.9, 2.6] as const,
    span: 10.6,
    minHeight: 6.7,
    yawLimit: 16,
    perspective: true,
    maxFov: 38,
  });
  // The camera and focus use the same local axes as the three modelled yards.
  const yard = (
    x: number,
    z: number,
    [ex, ey, ez]: CampusPose["target"],
    [tx, ty, tz]: CampusPose["target"],
    span: number,
  ) => {
    return {
      label: zh ? "看球场" : "See courts",
      target: courtPoint(x, z, tx, ty, tz - 17.5),
      offset: [
        (ex - tx) * c - (ez - tz) * s,
        ey - ty,
        (ez - tz) * c + (ex - tx) * s,
      ] as const,
      span,
      minHeight: span * 0.64,
      perspective: true,
      yawLimit: 5,
      maxFov: 76,
    };
  };
  // Keep the curved entrance and its suspended canopy clear in both views.
  const concertEntrance = [
    [471.7, 5, 434.5],
    [473, 1, 436.6],
    [484.1, 5, 430.4],
    [486, 1, 432.2],
    [492.2, 5, 421.2],
    [494.2, 1, 422.5],
  ] as const;
  const views: (Omit<Landmark, "url"> & {
    area: (typeof areas)[number]["id"];
  })[] = [
    {
      id: "entrance",
      area: "study",
      anchor: [289, 4, 538],
      zone: "plaza",
      target: [288.5, 4.7, 538],
      offset: [-3, 10.7, 41],
      span: 54,
      minHeight: 33,
      perspective: true,
      label: zh ? "中心广场" : "Central Square",
      description: zh
        ? "从南明门望去，「春华秋实」立在池心，两侧是蒲公英形的喷泉。走过任一座红拱桥，沿旗台旁的菱形铺地向北就到逸群楼。"
        : "Dandelion fountains flank “Spring Blossoms, Autumn Fruit” in the pool by Nanming Gate. Cross either red bridge and walk north past the flagpoles and diamond paving to Yiqun Building.",
      closeup: {
        label: zh ? "近看春华秋实" : "View sculpture",
        target: [288.33, 3.56, 534.4],
        offset: [-6.3, 1.57, 12.7],
        span: 18.2,
        minHeight: 10.4,
        pinClearance: [
          [286.4, 6.7, 534.4],
          [290.3, 6.7, 534.4],
          [288.33, 6.7, 532.5],
          [288.33, 6.7, 536.3],
          [288.33, 0.75, 534.4],
        ],
        yawLimit: 43,
        perspective: true,
        maxFov: 62,
      },
    },
    {
      id: "admin",
      area: "study",
      anchor: [291, 15, 466],
      zone: "plaza",
      target: [290.66, 8.4, 468],
      offset: [-1.8, 0.4, 51.4],
      span: 67,
      // Keep edge arrows and captions off the school name and passage on short screens.
      pinClearance: [
        [281.6, 22.9, 467.9],
        [299.5, 22.9, 468.5],
        [290.4, 1, 478],
      ],
      perspective: true,
      label: zh ? "逸群楼" : "Yiqun Building",
      description: zh
        ? "从中心广场登上两段台阶，穿过逸群楼中央的架空通道，两侧墙上可见浅色浮雕。楼内是学校的行政办公室。"
        : "Two flights of steps lead from Central Square to the passage through Yiqun Building, home to the school offices. Pale reliefs line both walls.",
      closeup: {
        label: zh ? "近看通道" : "View passage",
        target: [291, 4.27, 460],
        offset: [-3.7, -0.89, 14.8],
        span: 17.4,
        minHeight: 9.2,
        yawLimit: 11,
        pitchLimit: 12,
        perspective: true,
        maxFov: 76,
      },
    },
    {
      id: "dezhong",
      area: "study",
      anchor: [221, 21, 490],
      zone: "courts",
      target: [226, 9, 489],
      offset: [-81, 291, 99],
      span: 126,
      minHeight: 111,
      shortHeight: 96,
      label: zh ? "高三组团 · 德忠楼" : "Grade 12 · Dezhong Building",
      pinLabel: zh ? "高三·德忠楼" : "G12 · Dezhong",
      description: zh
        ? "德忠楼在中心广场西侧。北院里，蓝色羽毛球场与楼上垂下的绿植相映。球场布局仅作示意。"
        : "Dezhong stands west of Central Square. Greenery hangs from the galleries above the blue badminton courts in the north courtyard. The layout is illustrative.",
      yard: yard(226, 489, [14.2, 3.6, 6.3], [2.65, 3.8, -1.75], 27.5),
      closeup: {
        ...stairName(226, 489),
        // Frame the raised stair wall and the lower roof beyond its right edge.
        target: courtPoint(226, 489, 31.05, 16.72, 35.8),
        pinClearance: [
          courtPoint(226, 489, 31.12, 19.65, 37.55),
          courtPoint(226, 489, 31.12, 15.23, 37.55),
          courtPoint(226, 489, 29.5, 18.23, 29.55),
          courtPoint(226, 489, 29.5, 16.95, 29.55),
        ],
        offset: [21.6, -5.2, 5.3],
        span: 15.8,
        minHeight: 10.1,
      },
    },
    {
      id: "courts",
      area: "study",
      anchor: [358, 21, 498],
      zone: "courts",
      target: [355.3, 3, 480.8],
      offset: [-10, 308, 33],
      span: 136,
      minHeight: 134,
      shortHeight: 94,
      captionClearance: 10,
      label: zh ? "高二组团 · 其毅楼" : "Grade 11 · Qiyi Building",
      pinLabel: zh ? "高二·其毅楼" : "G11 · Qiyi",
      description: zh
        ? "其毅楼北院靠近科技艺术馆。羽毛球场边的庭院灯立在树荫下，球场布局仅作示意。三层玻璃连廊向东通往森璕楼。"
        : "In Qiyi’s north courtyard near the Science and Arts Centre, lamps stand in the shade beside the badminton courts. The layout is illustrative. The three-storey glass walkway leads east to Senxun.",
      yard: yard(354, 498, [19.4, 11.65, 6.4], [0.3, 2.1, 0], 34),
      closeup: stairName(354, 498),
    },
    {
      id: "skybridge",
      area: "study",
      // Use the middle roof bay to separate the three targets on short screens.
      anchor: [411.5, 19.2, 472.5],
      zone: "courts",
      target: [402, 9.1, 473.5],
      offset: [-4.86, -5.63, 30.7],
      span: 53,
      minHeight: 33.5,
      shortHeight: 28,
      pinClearance: [
        [387, 7, 472],
        [387, 18.5, 472],
        [422, 7, 475],
        [422, 18.5, 475],
      ],
      yawLimit: 9,
      perspective: true,
      label: zh ? "玻璃连廊" : "Glass walkway",
      description: zh
        ? "三层玻璃连廊横跨其毅楼和森璕楼之间的林荫路。玻璃窗上贴着介绍各个专业和国内外大学的白色海报。"
        : "A three-storey glass walkway spans the tree-lined road between Qiyi and Senxun. White posters on the windows introduce academic majors and universities in China and abroad.",
    },
    {
      id: "senxun",
      area: "study",
      anchor: [470, 21, 506],
      zone: "courts",
      target: [453.8, 3, 488.8],
      offset: [65, 310, 32],
      span: 136,
      minHeight: 118,
      shortHeight: 94,
      captionClearance: 10,
      label: zh ? "高一组团 · 森璕楼" : "Grade 10 · Senxun Building",
      pinLabel: zh ? "高一·森璕楼" : "G10 · Senxun",
      description: zh
        ? "森璕楼北院的羽毛球场铺着蓝绿相间的地面，布局仅作示意。沿三层玻璃连廊向西可到其毅楼，东侧道路通往大夏门。"
        : "The model shows a suggested layout of blue badminton courts on green paving in Senxun’s north courtyard. The three-storey glass walkway leads west to Qiyi and the road east to Daxia Gate.",
      yard: yard(452, 506, [12.7, 2.25, -6.05], [0.5, 3.8, 3.8], 24.8),
      closeup: stairName(452, 506),
    },
    {
      id: "yucui",
      area: "study",
      zone: "hill",
      anchor: [412, 59, 222],
      target: [402, 29, 277],
      offset: [96, 347, 383],
      span: 470,
      minHeight: 323,
      label: zh ? "毓翠山" : "Yucui Hill",
      description: zh
        ? "山径穿过松林和阔叶林。南麓的两座银顶属于科技艺术馆，蓝色曲顶下是音乐厅。山径走向与台阶为示意。"
        : "A path winds through pines and broadleaf trees. Look for the twin silver domes of the Science and Arts Centre and the blue roof of the Concert Hall. The path and steps are illustrative.",
      closeup: {
        label: zh ? "近看山径" : "View trail",
        target: [310, 30.5, 226.4],
        offset: [-10, 1, -7],
        span: 16,
        minHeight: 11,
        maxFov: 80,
        yawLimit: 9,
        pitchLimit: 15,
        perspective: true,
      },
    },
    {
      id: "science",
      area: "study",
      anchor: [381, 27, 393],
      zone: "hill",
      target: [418, 10, 404],
      offset: [44, 13, 51],
      span: 120,
      minHeight: 76,
      maxFov: 96,
      // Keep the academy caption and its edge arrow clear of both silver domes.
      pinClearance: [
        [313.8, 17.3, 398.8],
        [318.1, 24.2, 398.8],
        [318.1, 20, 403.1],
        [380.6, 25.6, 393.3],
        [388, 18.7, 393.3],
        [380.6, 18.7, 386],
      ],
      yawLimit: 12,
      perspective: true,
      label: zh ? "科技艺术馆" : "Science and Arts Centre",
      pinLabel: zh ? undefined : "Science & Arts",
      description: zh
        ? "银色大穹顶下，周光召题写的馆名正对前坪。双柱门廊上刻着任可澄的题词。沿退台向东，走下长阶就到音乐厅。"
        : "Below the larger dome, Zhou Guangzhao’s lettering overlooks the plaza. The gabled portico bears an inscription by Ren Kecheng. Steps to the east lead to the Concert Hall.",
      closeup: {
        label: zh ? "近看门厅" : "View entrance",
        target: [383, 11.4, 404],
        offset: [-7.63, -5.41, 22.14],
        span: 30.5,
        minHeight: 22.4,
        shortHeight: 22.4,
        pinClearance: [
          [378.6, 16.1, 403.7],
          [386.7, 17.9, 401.9],
          [378.6, 17.9, 403.7],
          [386.7, 16.1, 401.9],
          [374, 2.8, 409.6],
          [392, 2.8, 406.6],
          [381, 27, 395],
        ],
        yawLimit: 15,
        perspective: true,
      },
    },
    {
      id: "music",
      area: "study",
      anchor: [469, 22, 408],
      zone: "hill",
      target: [473, 9, 420],
      offset: [12, 15.8, 42],
      span: 72,
      minHeight: 49,
      shortHeight: 49,
      pinClearance: concertEntrance,
      yawLimit: 14,
      perspective: true,
      label: zh ? "音乐厅" : "Concert Hall",
      description: zh
        ? "青绿色玻璃沿音乐厅的弧形外墙铺开，斜拉索悬起入口上方的雨篷。"
        : "Teal glass follows the curve of the Concert Hall. Angled cables suspend the canopy above the entrance.",
      closeup: {
        label: zh ? "近看雨篷" : "View canopy",
        target: [479, 9, 429],
        offset: [11.5, -2, 18],
        span: 40,
        minHeight: 25.8,
        shortHeight: 25.8,
        pinClearance: [...concertEntrance, [483, 10, 430], [492, 10, 421]],
        yawLimit: 14,
        perspective: true,
      },
    },
    {
      id: "academy",
      area: "study",
      anchor: [303, 11, 409],
      zone: "garden",
      target: [295.1, 5.32, 415.6],
      offset: [-2.11, -0.09, 28.75],
      span: 36.8,
      pinClearance: [
        [294.26, 4.53, 425.59],
        [296.84, 1.64, 425.59],
      ],
      minHeight: 14.8,
      shortHeight: 13.4,
      yawLimit: 16,
      perspective: true,
      label: zh ? "正本书院" : "Zhengben Academy",
      description: zh
        ? "沿苾园的红栏栈道，从灰瓦方亭走到书院。半开的格扇后亮着方灯，山墙上的金字「正本書院」从右向左读。"
        : "Follow the red railings from the pavilion to the academy. Lanterns glow behind the lattice doors. Read the gold inscription on the gable from right to left.",
      closeup: {
        label: zh ? "近看方亭" : "View pavilion",
        pinClearance: [
          [305.03, 8.52, 410.72],
          [289.36, 8.63, 414.91],
        ],
        target: [295.03, 5.67, 414.2],
        offset: [-3.3, -0.38, 16],
        span: 19.8,
        minHeight: 11.23,
        shortHeight: 10.7,
        perspective: true,
        yawLimit: 8,
        maxFov: 93,
      },
    },
    {
      id: "library",
      area: "study",
      anchor: [233, 21, 266],
      zone: "centenary",
      target: [231, 7, 266],
      offset: [-146, 336, 227],
      span: 102,
      minHeight: 83,
      shortHeight: 83,
      label: zh ? "图书馆" : "Library",
      closeup: {
        label: zh ? "看正面" : "View entrance",
        // A little off axis, so the silver crest clears the library inscription.
        target: [204.58, 6, 269.21],
        offset: [-21.67, -3, 6.12],
        span: 34.6,
        minHeight: 24,
        shortHeight: 24,
        perspective: true,
        yawLimit: 16,
        maxFov: 84,
      },
      description: zh
        ? "「百年之娇」的银带在台阶前舒展。沿着两翼的白色竖肋向上看，红砖墙上的金色馆名下方有一扇圆窗。"
        : "Silver ribbons curl above the centenary sculpture’s stone base. White fins frame the two wings, with a round window below the library’s gold lettering.",
    },
    {
      id: "international",
      area: "intl",
      anchor: [631, 13, 342],
      zone: "intl",
      target: [650, 8.1, 342],
      offset: [-22.96, -2.95, -1.38],
      span: 22,
      yawLimit: 10,
      perspective: true,
      label: zh ? "国际部内院" : "International courtyard",
      description: zh
        ? "连廊上题有「中国灵魂　国际视野」「求真向善　未来领袖」。英文依照片暂拟，第二行的 integrity 尚待核实。"
        : "The gold lettering speaks of Chinese identity, global vision and integrity in future leaders. The English wording is provisional, especially “integrity”.",
      gate: {
        label: zh ? "看门廊" : "Entrance",
        title: zh ? "国际部入口连廊" : "International entrance walkway",
        description: zh
          ? "左侧食堂与右侧教学楼在车道上方相连，两端门洞位置为示意。门廊题有「贵阳一中国际部」和「International Department of Guiyang No.1 High School」。"
          : "The walkway crosses from the dining hall on the left to classrooms on the right. Door positions are approximate. The sign reads “贵阳一中国际部” and “International Department of Guiyang No.1 High School”.",
        target: [589.919, 2.98, 379.348],
        offset: [-0.591, -1.28, 9.832],
        span: 13.7,
        minHeight: 8.5,
        maxFov: 82,
        yawLimit: 5,
        perspective: true,
        pinClearance: [
          [584.6, 3.56, 379.03],
          [595.24, 3.56, 379.67],
          [584.6, 5.09, 379.03],
          [595.24, 5.09, 379.67],
        ],
      },
      closeup: {
        label: zh ? "放大题字" : "Read inscription",
        target: [650, 9.35, 342],
        offset: [-10.98, 0, -0.66],
        span: 8.15,
        yawLimit: 10,
        perspective: true,
      },
    },
    {
      id: "international-dining",
      area: "intl",
      anchor: [568, 15, 355],
      zone: "intl",
      target: [578, 5, 366],
      offset: [41, 112, 133],
      span: 70,
      minHeight: 46,
      label: zh ? "五、六食堂" : "Dining halls 5 & 6",
      description: zh
        ? "穿过门廊，左手边的外梯从地面直通二楼六食堂。校图标出了第五食堂，一层的分界尚未核实。"
        : "Just inside the entrance, the stairs on the left (west) lead straight up to Hall 6 on the second floor. The map marks Hall 5 here. Ground-floor boundaries are uncertain.",
      closeup: {
        label: zh ? "六食堂外梯" : "Hall 6 stairs",
        target: [582.2, 3, 367.71],
        offset: [3.92, -0.07, 7.13],
        span: 12,
        minHeight: 7.45,
        maxFov: 85,
        yawLimit: 6,
        perspective: true,
        pinClearance: [
          [578.75, 0.2, 373.07],
          [583.75, 0.2, 373.37],
          [579.19, 3.8, 365.88],
          [584.18, 3.8, 366.18],
        ],
      },
    },
    {
      id: "intl-services",
      area: "intl",
      anchor: [599, 21, 306],
      zone: "intl",
      target: [604, 10, 310],
      offset: [13, -3, 12],
      span: 37,
      minHeight: 28,
      perspective: true,
      maxFov: 90,
      yawLimit: 10,
      label: zh ? "外教楼 · 超市与洗衣区" : "Faculty flats · Shop & laundry",
      description: zh
        ? "面向五食堂北侧的外教楼，左侧是洗衣房，右侧是超市。模型按 1∶2 设置门面宽度，图标与陈设为示意。"
        : "Facing the curved building north of Dining Hall 5, the laundry is on the left and the shop on the right. The model gives the shop twice the frontage. Icons and fittings are illustrative.",
      closeup: {
        label: zh ? "近看店面" : "View storefronts",
        target: [605.54, 1.87, 308.2],
        offset: [9.13, 0.14, 7.79],
        span: 16,
        minHeight: 6,
        maxFov: 99,
        pinClearance: [
          [602.05, 0.15, 313.38],
          [610.11, 0.15, 303.94],
          [602.05, 3.2, 313.38],
          [610.11, 3.2, 303.94],
        ],
        yawLimit: 9,
        perspective: true,
      },
    },
    {
      id: "international-life",
      area: "intl",
      anchor: [643, 19, 292],
      zone: "intl",
      target: [648, 8, 277],
      offset: [105, 137, 128],
      span: 113,
      dorms: [
        [10, 643, 18, 298],
        [11, 653, 18, 256],
      ],
      label: zh ? "国际部宿舍" : "International residences",
      description: zh
        ? "国际部宿舍南侧为 10 栋，北侧为 11 栋。"
        : "International residence 10 is south of 11.",
    },
    {
      id: "east",
      area: "east",
      anchor: [541, 1, 479],
      zone: "east-sport",
      target: [551, 1, 486],
      offset: [-12, 110, 154],
      span: 111,
      minHeight: 91,
      label: zh ? "小田径场" : "East track",
      closeup: {
        label: zh ? "向东看新楼" : "Look east",
        target: [621, 4.2, 495],
        offset: [-48, 5.2, 1],
        span: 96,
        perspective: true,
        yawLimit: 42,
        maxFov: 112,
      },
      description: zh
        ? "蓝色跑道东侧是下沉篮球场。向东看，北楼向西转折，南楼呈长条形。两栋新楼的外观为推估。"
        : "The basketball courts sit below the blue track. Look east to see the north block turn west and the long south block. Both designs are estimates.",
    },
    {
      id: "basketball",
      area: "east",
      anchor: [604, -1, 518],
      zone: "east-sport",
      target: [594.78, 0.58, 470.54],
      offset: [3.21, 2.21, 6.51],
      span: 8.1,
      perspective: true,
      yawLimit: 36,
      label: zh ? "篮球场" : "Basketball courts",
      closeup: {
        label: zh ? "从栏杆边看" : "View from railing",
        target: [594, -0.35, 465],
        offset: [-7.7, 2.31, -21],
        span: 30,
        perspective: true,
        yawLimit: 14,
        maxFov: 62,
      },
      description: zh
        ? "从篮下向北望，左侧挡墙上方是足球场。沿北端台阶可以走上跑道，场地高差为示意。"
        : "Look north past the hoop to the steps up to the track. The pitch is above the wall on the left. The height difference is approximate.",
    },
    {
      id: "south-courts",
      area: "east",
      anchor: [534, 1, 563],
      zone: "east-sport",
      target: [538.49, 1.05, 562.78],
      offset: [-4.05, 2.15, 11.17],
      span: 14.6,
      perspective: true,
      yawLimit: 28,
      label: zh ? "网球场" : "Tennis courts",
      description: zh
        ? "网球场沿小田径场南弯道排开。隔网向北看，蓝色跑道就在球场对面。"
        : "The tennis courts follow the southern bend of the east track. Look north across the net to see the blue running lanes.",
    },
    {
      id: "lake",
      area: "life",
      anchor: [319, 2, 64],
      zone: "north",
      target: [325, 8, 42],
      offset: [-84, 255, 225],
      span: 176,
      minHeight: 143,
      label: zh ? "丫丫湖光" : "Reflections on Yaya Lake",
      description: zh
        ? "丫丫湖沿毓翠山脚向南收窄。站在湖畔的恐龙雕塑旁，隔水可见北岸蓝瓦红墙的教师宿舍。"
        : "Yaya Lake narrows southward along the foot of Yucui Hill. From the dinosaur sculpture, look across to the blue roofs and red walls of the faculty residence on the north bank.",
      closeup: {
        label: zh ? "近看湖岸" : "Lakeside view",
        target: [304.8, 4.45, 55.1],
        offset: [-8.43, 0.09, 16.25],
        span: 16.8,
        minHeight: 11.9,
        shortHeight: 11.9,
        maxFov: 48,
        perspective: true,
        yawLimit: 10,
        pinClearance: [
          [301, 0, 53],
          [306, 3.4, 58],
          [320, 21, -16],
          [360, 0, -16],
        ],
      },
    },
    {
      id: "residences",
      area: "life",
      anchor: [223, 22, 78],
      zone: "residences",
      target: [260, 11, 60],
      // A steeper angle separates the numbered roofs even on narrow screens.
      offset: [0, 295, 130],
      span: 250,
      minHeight: 221,
      // Building number and roof centre in the model's coordinate system.
      dorms: [
        [1, 177, 23, 88],
        [2, 174, 23, 47],
        [3, 240, 23, 43],
        [4, 243, 23, 84],
        [5, 247, 23, 122],
        [6, 297, 23, 136],
        [7, 353, 23, 145],
        [8, 229, 23, 0],
        [9, 283, 23, -7],
      ],
      label: zh ? "学生宿舍" : "Student residences",
      description: zh
        ? "食堂东侧是 1、2 栋，沿湖是 3 至 7 栋，8、9 栋位于丫丫湖北岸。"
        : "Buildings 1–2 are east of the dining halls, 3–7 follow the shore and 8–9 stand on the north bank of Yaya Lake.",
    },
    {
      id: "dining",
      area: "life",
      anchor: [95, 13, 105],
      zone: "services",
      target: [95, 4, 105],
      offset: [137, 75, -5.46],
      span: 118,
      label: zh ? "学生食堂" : "Student dining",
      description: zh
        ? "沿绿篱之间的宽梯上到二层平台，右手边是第二食堂。往三号门走，南楼转角是第三食堂和校园超市。"
        : "Climb the wide steps between the hedges. Dining Hall 2 is on the right. Near Gate 3, Dining Hall 3 and the campus supermarket meet at the corner of the south building.",
      closeup: {
        label: zh ? "近看楼梯" : "View stairs",
        target: [101, 3.52, 105.04],
        offset: [22, 3.45, 1.48],
        span: 32,
        minHeight: 21,
        perspective: true,
        yawLimit: 12,
      },
    },
    {
      id: "sport",
      area: "west",
      anchor: [120, 23, 447],
      zone: "sport",
      target: [120, 10, 438],
      offset: [-280, 208, -112],
      span: 218,
      label: zh ? "体育馆与大夏体育馆" : "Gyms & pool",
      description: zh
        ? "左侧是大夏体育馆，右侧银色屋顶下是体育馆和游泳馆。两侧外梯按大夏体育馆建成前的照片复原。"
        : "Daxia Gymnasium is on the left. The silver roof on the right covers the gym and pool. The twin stairs follow a photo taken before Daxia was built.",
      closeup: {
        label: zh ? "近看外梯" : "View exterior stairs",
        target: [118.4, 9.8, 440],
        offset: [0.94, 7.8, -26],
        span: 73,
        minHeight: 36,
        shortHeight: 32,
        perspective: true,
        yawLimit: 18,
        maxFov: 123,
      },
    },
    {
      id: "west",
      area: "west",
      anchor: [117, 1, 273],
      zone: "sport",
      target: [117, 4, 278],
      offset: [228, 594, -600],
      span: 266,
      label: zh ? "大田径场" : "Main track",
      description: zh
        ? "从大田径场向南看，三根旗杆立在跑道边，身后是大夏体育馆的红墙、蓝窗和白色竖肋。"
        : "Look south from the track to see three flagpoles against the red walls, blue windows and white fins of Daxia Gymnasium.",
      closeup: {
        label: zh ? "近看旗杆" : "View flagpoles",
        target: [120.05, 7.8, 341.2],
        offset: [36, -4.9, -18],
        span: 36,
        yawLimit: 18,
        maxFov: 36,
        perspective: true,
      },
    },
    {
      id: "history",
      area: "life",
      anchor: [106, 4, 180],
      zone: "history",
      target: [106, 0.65, 176],
      offset: [20.5, 1, -5],
      span: 29,
      yawLimit: 6,
      pitchLimit: 5,
      perspective: true,
      label: zh ? "校史墙与模范门" : "History wall & Mofan Gate",
      description: zh
        ? "沿食堂前的缓坡走向三号门，校史墙在大田径场一侧。抬头可见檐下的“贵阳第一中学”六字。"
        : "Follow the gentle slope past the dining halls and the history wall by the track. Six characters spell out the school’s name under the eaves of Gate 3.",
      closeup: {
        label: zh ? "近看三号门" : "View Gate 3",
        // Outer corners of the six soffit panels, from mofan.portal.
        pinClearance: [
          [56.98, 1.89, 168.92],
          [58.12, 1.89, 168.92],
          [58.12, 1.89, 175.08],
          [56.98, 1.89, 175.08],
        ],
        target: [58, 0.72, 172],
        offset: [-12.25, -2.13, -0.38],
        span: 18.9,
        minHeight: 9.8,
        maxFov: 83,
        yawLimit: 9,
        perspective: true,
      },
    },
  ];
  // The parent controls navigation. A close-up can have a separate detail file.
  // Place pins above solid roofs. Camera targets remain inside the buildings.
  const roofs: Record<string, number> = {
    clinic: 10,
    "hall-2": 14,
    "hall-5": 16,
    "hall-6": 13,
    "intl-gate": 8,
    "daxia-gym": 26,
    pool: 24,
    gym: 24,
    pavilion: 13,
    centenary: 11.4,
    "daxia-gate": 8,
    "zhongshan-gate": 5,
    "shiyuan-gate": 8,
    mofan: 6,
  };
  const stop = (id: string) => views.find((item) => item.id === id)!;
  type Location = Pick<(typeof views)[number], "area" | "zone">;
  function add(
    location: string | Location,
    id: string,
    cn: string,
    en: string,
    pose: CampusPose,
    note?: [string, string] | string,
    height = roofs[id],
    detailZone?: Location["zone"],
  ) {
    const group = typeof location === "string" ? stop(location) : location;
    const label = zh ? cn : en;
    const context = "label" in group
      ? group.label
      : areas.find((a) => a.id === group.area)!.label;
    views.push({
      ...pose,
      id,
      label,
      area: group.area,
      zone: detailZone ?? group.zone,
      parent: typeof location === "string" ? location : undefined,
      anchor: [pose.target[0], height ?? pose.target[1], pose.target[2]],
      description: typeof note === "string"
        ? note
        : note
        ? note[zh ? 0 : 1]
        : zh
        ? `从${context}附近看${label}。`
        : `${label} near ${context}.`,
    });
  }
  function aerial(
    target: CampusPose["target"],
    span: number,
    offset: CampusPose["offset"] = [32, 93, 65],
  ): CampusPose {
    return { target, offset, span, minHeight: span * 0.7 };
  }

  const gate = stop("international").gate!;
  const gatePose: CampusPose = {
    target: gate.target,
    offset: gate.offset,
    span: gate.span,
    minHeight: gate.minHeight,
    maxFov: gate.maxFov,
    perspective: gate.perspective,
    yawLimit: gate.yawLimit,
    pinClearance: gate.pinClearance,
  };
  add(
    "entrance",
    "nanming",
    "南明门",
    "Nanming Gate",
    aerial([287.7, 2, 552.29], 36, [0, 25, 64]),
    [
      "一号门位于中心广场南端。",
      "Gate 1 is at the south end of Central Square.",
    ],
  );
  add(
    "entrance",
    "spring-fruit",
    "春华秋实",
    "Spring Blossoms, Autumn Fruit",
    stop("entrance").closeup!,
    [
      "裂开的果壳露出一颗颗金色种子。沿水面看向两侧，红色拱桥之间各有一簇蒲公英形的水花。",
      "The split fruit reveals rows of golden seeds. Look across the water for the dandelion fountains between the two red bridges.",
    ],
    6.8,
    "spring-fruit",
  );
  // Two sightlines through the same opening. Stay on the loaded plaza
  // and overview meshes, even with a telephoto field of view.
  stop("spring-fruit").closeup = {
    label: zh ? "隔桥望方亭" : "Pavilion beyond the bridge",
    target: [290.7, 5.18, 466.59],
    offset: [8.89, -3.5, 100.48],
    span: 15.2,
    minHeight: 9.8,
    shortHeight: 9.4,
    maxFov: 10.8,
    pinClearance: [[286, 7.44, 467], [296, 1.56, 467]],
    perspective: true,
    yawLimit: 2,
    pitchLimit: 2,
  };
  add(
    "entrance",
    "plaza-flags",
    "中心广场旗台",
    "Central Square flag platform",
    {
      target: [288.56, 9, 527.57],
      offset: [-12, 3, 23],
      span: 30,
      minHeight: 22,
      maxFov: 88,
      perspective: true,
      yawLimit: 14,
    },
    [
      "旗台位于春华秋实北侧。校徽右侧写着「貴陽第一中学」，下方是英文校名。",
      "The flag platform stands north of Spring Blossoms, Autumn Fruit. Look closer for the school crest and bilingual name.",
    ],
  );
  stop("plaza-flags").closeup = {
    label: zh ? "近看校旗" : "View school flag",
    target: [289.6, 17.13, 527.66],
    offset: [0.15, 0.27, 3.95],
    span: 2.46,
    minHeight: 1.9,
    perspective: true,
    maxFov: 62,
    yawLimit: 22,
  };
  for (
    const [side, cn, en, x, z] of [
      ["west", "西", "West", 253, 550],
      ["east", "东", "East", 323, 555],
    ] as const
  ) {
    add(
      "entrance",
      `${side}-bike-shed`,
      `${cn}侧自行车棚`,
      `${en} bicycle shelter`,
      {
        target: [x, 1.46, z],
        offset: [side === "west" ? 5.6 : -5.6, .88, -9.4],
        span: 16.3,
        minHeight: 7.4,
        maxFov: 85,
        yawLimit: 20,
        perspective: true,
      },
      [
        `从南明门沿横路向${cn}走，在车棚前回望成排的自行车。棚位和车辆布置参考原版漫游，实际位置待核实。`,
        `Follow the road ${side} from Nanming Gate to the rows of bicycles. The shelter and bikes follow the original virtual tour. Their exact positions are unconfirmed.`,
      ],
      3,
    );
  }
  add(
    "admin",
    "yiqun-model",
    "逸群楼沙盘",
    "Yiqun campus model",
    {
      target: [291, 2.6, 458],
      offset: [-.24, .91, 7],
      span: 9.8,
      minHeight: 4.7,
      maxFov: 74,
      perspective: true,
      yawLimit: 12,
      pitchLimit: 14,
    },
    [
      "逸群楼中央通道的浮雕之间摆着校园沙盘。站在沙盘旁朝山侧看，前方是红白相间的用心雕塑和正本书院，左边是苾园月门。",
      "Stand beside the campus model between the reliefs in Yiqun’s central passage. Looking toward the hill, the red and white heart and Zhengben Academy are ahead. The moon gate is to the left.",
    ],
  );
  stop("yiqun-model").closeup = {
    label: zh ? "楼前望书院" : "Academy through Yiqun",
    target: [290.7, 4.13, 466.59],
    offset: [-1.31, -2.33, 37.38],
    span: 14.8,
    minHeight: 9.8,
    shortHeight: 9.4,
    // On tall phones, frame the passage below the toolbar and cropped name.
    maxFov: 22,
    pinClearance: [[286, 7.44, 467], [296, 1.56, 467]],
    perspective: true,
    yawLimit: 6,
    pitchLimit: 3,
  };
  // The nine teaching-wing choices in the original tour are exterior
  // viewpoints here. Use the same local frame as the existing court views.
  for (
    const [parent, key, cn, en, x, z] of [
      ["dezhong", "dezhong", "德忠楼", "Dezhong", 226, 489],
      ["courts", "qiyi", "其毅楼", "Qiyi", 354, 498],
      ["senxun", "senxun", "森璕楼", "Senxun", 452, 506],
    ] as const
  ) {
    const north = key === "senxun" ? 14 : -14;
    for (
      const [wing, name, title, pin, east, south, across, eye, view, scene] of [
        [
          "arcade",
          "北楼架空层",
          "north arcade",
          ["北楼", "North wing"],
          north,
          -27.6,
          north < 0 ? 9 : -9,
          -17.7,
          "从羽毛球场望向北楼，栏杆和绿植沿着各层走廊展开。",
          "Look from the badminton courts toward the galleries and trailing plants of the north wing.",
        ],
        [
          "study",
          "中楼自习室",
          "middle study room",
          ["中楼", "Middle wing"],
          -2.7,
          6.85,
          // The eye is on the paved walk, clear of the west notice board.
          -4.95,
          15.8,
          "从南院望向中楼，成排的教室窗户正对着庭院。",
          "Rows of classroom windows overlook the south courtyard from the middle wing.",
        ],
        [
          "lab",
          "南楼实验室",
          "south laboratory",
          ["南楼", "South wing"],
          -2.7,
          27.6,
          10.55,
          17.6,
          "隔着南院看南楼一层，长廊沿楼身向两侧楼梯延伸。",
          "From the south courtyard, follow the ground-floor gallery toward the stairs on either side.",
        ],
      ] as const
    ) {
      const id = `${key}-${wing}`;
      add(
        parent,
        id,
        `${cn} · ${name}`,
        `${en} ${title}`,
        {
          target: courtPoint(x, z, east, 2.73, south),
          offset: courtPoint(0, 0, across, -.74, eye - south),
          span: 22.5,
          minHeight: 12.5,
          maxFov: 92,
          yawLimit: 21,
          perspective: true,
        },
        [
          view + "此处展示外观，首层用途沿用原版漫游的标注。",
          scene + " This exterior view uses the original tour’s room labels.",
        ],
        6.6,
      );
      stop(id).pinLabel = pin[zh ? 0 : 1];
    }
  }
  add(
    "courts",
    "badminton",
    "羽毛球场",
    "Badminton courts",
    {
      target: courtPoint(354, 498, 0, 1.2, -17.5),
      offset: [10.7, 3.15, 6.45],
      span: 23,
      minHeight: 10.6,
      maxFov: 91,
      perspective: true,
      yawLimit: 19,
    },
    [
      "其毅楼北院里，蓝色球场夹在两排教学楼之间。球网和场地分布为示意。",
      "Blue courts lie between the two classroom wings in Qiyi’s north courtyard. The arrangement of the courts and nets is illustrative.",
    ],
  );
  add(
    "academy",
    "bi-garden",
    "苾园桃李",
    "Blossoms at Bi Garden",
    {
      target: [276, 3.39, 431.33],
      offset: [-0.48, -0.6, 6.9],
      span: 7.2,
      minHeight: 6.48,
      shortHeight: 6.48,
      perspective: true,
      yawLimit: 16,
    },
    [
      "从逸群楼沙盘朝正本书院望去，苾园月门在左侧。过校道左行，透过回纹门圈能看见石台上的盆景。门外红栏栈道通往方亭和书院。",
      "Look toward Zhengben Academy from the model in Yiqun Building. Cross the road and turn left for the moon gate, which frames a bonsai on a stone plinth. The boardwalk outside leads to the pavilion and academy.",
    ],
    6.5,
    "bi-garden",
  );
  add(
    "academy",
    "centenary-roots",
    "百年之根",
    "Roots of a Century",
    {
      target: [286.38, 3.32, 421.45],
      offset: [2.34, 1.11, 5.45],
      span: 13.16,
      minHeight: 9.52,
      shortHeight: 8.5,
      perspective: true,
      yawLimit: 15,
    },
    [
      "池边树下的灰石上，四个朱红大字从上往下读作「百年之根」。右边的叠瀑从方亭前流入池中。",
      "Read the four red characters on the stone from top to bottom. They say “Roots of a Century”. To the right, water tumbles down from the pavilion into the pond.",
    ],
    4.7,
  );
  add(
    "academy",
    "li-duanfen",
    "李端棻雕像",
    "Li Duanfen statue",
    {
      target: [295.55, 2.64, 425.59],
      offset: [-0.04, 0.54, 6.38],
      span: 6.21,
      minHeight: 6.36,
      shortHeight: 6.29,
      maxFov: 58,
      perspective: true,
      yawLimit: 28,
    },
    [
      "李端棻铜像右手斜持卷册，左臂背在身后。长须下是立领和斜襟盘扣，像座上刻着姓名与「1833–1907」。",
      "Li Duanfen holds a scroll in his right hand with his left arm behind his back. His beard reaches the high collar of his robe. The base bears his name and the dates 1833–1907.",
    ],
    // Separate the small-screen caption from both the face and the academy plaque.
    8.4,
  );
  stop("li-duanfen").closeup = {
    label: zh ? "近看铜像" : "View portrait",
    target: [295.51, 3.36, 425.78],
    offset: [1.78, -0.17, 4.13],
    span: 3.73,
    minHeight: 2.56,
    shortHeight: 2.54,
    perspective: true,
    yawLimit: 24,
  };
  add(
    "academy",
    "pavilion",
    "方亭",
    "Garden pavilion",
    {
      target: [289.5, 4.86, 415.1],
      offset: [8.73, 0.31, -2.61],
      span: 12.7,
      minHeight: 10.7,
      maxFov: 91,
      yawLimit: 4,
      pitchLimit: 8,
      perspective: true,
    },
    [
      "从书院一侧沿红栏木栈道望向方亭。",
      "Look along the red-railed boardwalk from the academy toward the pavilion.",
    ],
  );
  add(
    "academy",
    "yongxin",
    "用心雕塑",
    "Yongxin heart sculpture",
    {
      target: [292.25, 1.2, 425.55],
      offset: [-.25, .87, 5.45],
      span: 7.3,
      minHeight: 4.75,
      maxFov: 75,
      perspective: true,
      yawLimit: 16,
    },
    [
      "面向正本书院，李端棻雕像左侧是红白相间的心形雕塑。透过心形轮廓可以望见池边的叠石。",
      "Facing Zhengben Academy, look left of the Li Duanfen statue for the red and white heart. Its outline frames the rocks beside the pond.",
    ],
  );
  add(
    "library",
    "centenary",
    "百年之娇",
    "Centenary sculpture",
    {
      target: [195.67, 4.38, 267.81],
      offset: [-13.75, 1.49, 2.8],
      span: 21,
      minHeight: 13.8,
      perspective: true,
      yawLimit: 15,
    },
    [
      "迎着图书馆正门望去，「百年之娇」的银带托起金珠。",
      "Silver ribbons cradle gold beads against the backdrop of the library entrance.",
    ],
  );
  add(
    "lake",
    "lakeside-sculpture",
    "湖畔雕塑",
    "Lakeside sculpture",
    {
      target: [303.8, 3.35, 55.8],
      offset: [-4.8, -.63, 9.2],
      span: 12.5,
      minHeight: 9,
      maxFov: 72,
      perspective: true,
      yawLimit: 14,
    },
    [
      "丫丫湖西岸的步道在这里拓宽。沿花坛往上看，恐龙雕塑的长颈从树梢间探出。",
      "The path widens on the west bank of Yaya Lake. Look above the flower beds for the long neck of the dinosaur sculpture.",
    ],
    4.3,
  );
  add(
    "east",
    "east-extension",
    "东区扩建",
    "East extension",
    {
      target: [650, 8, 472],
      offset: [-22, -4.6, 8],
      span: 38,
      minHeight: 21.8,
      maxFov: 86,
      perspective: true,
      yawLimit: 17,
    },
    [
      "从篮球场一侧向东看，台阶通往北楼外廊。楼体、外廊和阅览室方位参考原版漫游，均为推估。",
      "Look east from the basketball courts toward the steps and open gallery of the north block. The building, gallery and reading-room location are inferred from the original virtual tour.",
    ],
    8,
  );
  add(
    { area: "life", zone: "services" },
    "clinic",
    "医疗站",
    "Medical station",
    aerial([202, 4, 177.5], 45, [-10, 40, 76]),
    [
      "食堂东南的路口旁，白色挑架围着二层露台。门廊位置、标识和绿化为示意。",
      "A white trellis frames the terrace southeast of the dining halls. The entrance, symbol and planting are illustrative.",
    ],
  );
  stop("clinic").closeup = {
    label: zh ? "近看门廊" : "View entrance",
    target: [200.86, 3.68, 183.6],
    offset: [-3, 1.3, 16.5],
    span: 25,
    minHeight: 13,
    maxFov: 61,
    perspective: true,
    yawLimit: 13,
  };
  add(
    { area: "life", zone: "north" },
    "faculty-residence",
    "教师宿舍",
    "Faculty residence",
    aerial([340, 9, -16], 64, [-30, 22, 54]),
    [
      "教师宿舍位于丫丫湖北岸、9 栋东侧。临湖一侧的低楼后方是带开放式外廊的高楼。",
      "The faculty residence stands east of Residence 9 on the north bank of Yaya Lake. An open gallery overlooks the lower lakeside wing.",
    ],
    23,
  );
  stop("faculty-residence").closeup = {
    label: zh ? "近看外廊" : "View gallery",
    target: [338, 12.1, -11],
    offset: [-12, 3.5, 26],
    span: 39,
    minHeight: 21,
    maxFov: 55,
    perspective: true,
    yawLimit: 16,
  };
  add(
    { area: "life", zone: "boya" },
    "changhong-boya",
    "长虹博雅",
    "Changhong Boya",
    {
      target: [181, 2.64, 125],
      offset: [-9, 1.46, 23],
      span: 33,
      minHeight: 15,
      maxFov: 59,
      perspective: true,
      yawLimit: 18,
    },
    [
      "宿舍 1 栋南侧的椭圆草坪上，花树掩映着石柱长廊。走近坐像，可以看到交握的双手和铺在膝上的格表。",
      "On the oval lawn south of Residence 1, flowering trees frame a stone pergola. The seated figure clasps his hands over a gridded sheet on his knee.",
    ],
    7,
  );
  stop("changhong-boya").closeup = {
    label: zh ? "近看坐像" : "View statue",
    target: [181, 1.34, 129.48],
    offset: [0.35, 0.36, 4.35],
    span: 4.2,
    minHeight: 3.55,
    maxFov: 48,
    perspective: true,
    yawLimit: 28,
    pinClearance: [
      [180.36, 2.68, 129.4],
      [181.66, 0.14, 130],
    ],
  };
  add(
    { area: "life", zone: "services" },
    "campus-supermarket",
    "校园超市",
    "Campus supermarket",
    {
      target: [95.92, 2.47, 153.3],
      offset: [7.65, -0.76, 10.67],
      span: 24,
      minHeight: 12,
      maxFov: 88,
      perspective: true,
      yawLimit: 16,
      pitchLimit: 4,
      pinClearance: [
        [83.7, 4.4, 154],
        [102.2, 1.1, 153],
      ],
    },
    [
      "三号门附近，校史墙对面是贵阳一中校园超市。沿木色招牌走到右侧，转过红砖墙角就是第三食堂。",
      "Opposite the history wall near Gate 3, follow the timber sign to the right. Dining Hall 3 is around the brick corner.",
    ],
    7,
  );
  stop("campus-supermarket").closeup = {
    label: zh ? "看转角" : "View corner",
    target: [108, 3.36, 150.08],
    offset: [14.1, -1.12, 13.44],
    span: 32,
    minHeight: 16,
    maxFov: 74,
    perspective: true,
    yawLimit: 8,
    pinClearance: [
      [105, 4.6, 153],
      [110.72, 1.1, 141],
    ],
  };
  add(
    "dining",
    "hall-3",
    "第三食堂",
    "Dining Hall 3",
    {
      target: [110.55, 1.85, 143.26],
      offset: [13, 0.85, 6.8],
      span: 18,
      minHeight: 10,
      maxFov: 64,
      perspective: true,
      yawLimit: 18,
    },
    [
      "第三食堂的红白门牌位于南楼一层，转角另一面是校园超市。",
      "Look for the red and white sign on the ground floor of the south building. The campus supermarket is around the corner.",
    ],
    8,
  );
  add("dining", "hall-2", "第二食堂", "Dining Hall 2", {
    target: [96.21, 5.19, 99.22],
    offset: [1, -0.32, 8.6],
    span: 11,
    minHeight: 6.5,
    maxFov: 62,
    perspective: true,
    yawLimit: 14,
  });
  add(
    "international",
    "intl-gate",
    "国际部入口连廊",
    "International entrance walkway",
    gatePose,
    gate.description,
  );
  add(
    "international-dining",
    "hall-5",
    "第五食堂",
    "Dining Hall 5",
    aerial([568, 8, 355], 81, [50, 57, 23]),
    [
      "按校图展示食堂楼外观，一层分界尚未核实。",
      "Exterior view based on the map. Ground-floor boundaries are unconfirmed.",
    ],
  );
  add(
    "international-dining",
    "hall-6",
    "第六食堂",
    "Dining Hall 6",
    stop("international-dining").closeup!,
    [
      "从西侧外梯上二楼可到六食堂。",
      "The west stairs lead to Hall 6 on the second floor.",
    ],
  );
  add("history", "history-wall", "校史墙", "History wall", {
    target: [104, 0.45, 180],
    offset: [8, 1.6, -8],
    yawLimit: 5,
    pitchLimit: 8,
    span: 26,
    perspective: true,
  });
  add("history", "mofan", "模范门", "Mofan Gate", stop("history").closeup!, [
    "三号门位于校史墙西侧。",
    "Gate 3 stands west of the history wall.",
  ]);
  add(
    "sport",
    "daxia-gym",
    "大夏体育馆",
    "Daxia Gymnasium",
    aerial([122, 10, 384], 135, [-60, 70, -117]),
  );
  add(
    "sport",
    "pool",
    "游泳馆",
    "Swimming pool",
    aerial([117, 10, 469], 129, [-41, 62, -103]),
    [
      "从北侧看合馆外观。游泳馆与体育馆共用银色屋顶。",
      "North exterior of the shared building. The pool and gym share the silver roof.",
    ],
  );
  add(
    "sport",
    "gym",
    "体育馆",
    "Gymnasium",
    aerial([117, 10, 485], 129, [-41, 62, 103]),
    [
      "从南侧看体育馆与游泳馆所在的合馆。",
      "South exterior of the shared gym and pool building.",
    ],
  );
  add(
    "west",
    "west-flags",
    "西场旗杆",
    "Main track flagpoles",
    stop("west").closeup!,
    [
      "从跑道向南看校旗，背后是大夏体育馆。校徽底部的「1906」是建校年份。",
      "Look south from the track towards the school flag and Daxia Gymnasium. The crest bears the founding year, 1906.",
    ],
  );
  stop("west-flags").closeup = {
    label: zh ? "近看校旗" : "View school flag",
    target: [117.28, 16.29, 339.93],
    offset: [-0.2, 0.15, -4.8],
    span: 3.39,
    minHeight: 2.6,
    perspective: true,
    maxFov: 63,
    yawLimit: 22,
  };
  add(
    "east",
    "east-football",
    "东足球场",
    "East football pitch",
    aerial([551, 1, 487], 132, [62, 154, 3]),
  );
  add(
    "west",
    "west-football",
    "西足球场",
    "West football pitch",
    aerial([116.5, 1, 273], 180, [62, 154, 3]),
    [
      "从西足球场朝跑道看，橙色挑檐下是西看台，正中平台前有弧形白色护栏。",
      "Look across the running lanes to the west stand, with its orange canopy and curved white rail along the central platform.",
    ],
  );
  stop("west-football").closeup = {
    label: zh ? "近看西看台" : "View west stand",
    target: [71, 3.4, 274],
    offset: [19, -0.6, 35],
    span: 56,
    maxFov: 88,
    yawLimit: 18,
    perspective: true,
  };
  // Stand inside the roadside tree line. The guardhouse is to the right.
  function gateApproach(
    target: CampusPose["target"],
    offset: CampusPose["offset"],
  ): CampusPose {
    return {
      target,
      offset,
      span: 25,
      minHeight: 13,
      perspective: true,
      yawLimit: 8,
    };
  }
  const gateNote: [string, string] = [
    "入口按校图定位，门楼外观为示意。",
    "Map-based entrance with an illustrative gatehouse.",
  ];
  add(
    { area: "east", zone: "east-sport" },
    "daxia-gate",
    "大夏门",
    "Daxia Gate",
    gateApproach([501.6, 3.15, 586], [2, 2, 19]),
    gateNote,
  );
  add(
    { area: "life", zone: "services" },
    "zhongshan-gate",
    "中山门",
    "Zhongshan Gate",
    gateApproach([54, 0.12, 45.6], [-19, 2, -1]),
    gateNote,
  );
  add(
    { area: "west", zone: "sport" },
    "shiyuan-gate",
    "师院门",
    "Shiyuan Gate",
    gateApproach([50, 3.16, 476.6], [-19, 2, 3]),
    [
      "五号门按校图示意，名称、牌匾和准确位置待核实。",
      "Gate 5 is illustrative. Its name, sign and exact position remain unverified.",
    ],
  );
  add(
    { area: "study", zone: "zhuguang" },
    "zhuguang",
    "筑光早樱",
    "Early Cherries at Zhuguang",
    {
      target: [556.1, 2.96, 402],
      offset: [-4.76, -0.52, 11.8],
      span: 14.6,
      minHeight: 9.5,
      maxFov: 61,
      perspective: true,
      yawLimit: 19,
    },
    [
      "浅粉色的早樱沿石阶前的步道开放，树下是一圈圈青草，矮墙后是红花篱。暂按音乐厅以东、国际部南侧的步道示意。",
      "Pale cherry blossoms line the paved walk, with grass around each trunk and a red hedge behind the low wall. The location east of the Concert Hall and south of the International Division is approximate.",
    ],
    7.5,
  );
  add(
    { area: "study", zone: "yiqi" },
    "yiqi",
    "逸栖晓月",
    "Dawn Moon at Yiqi Pavilion",
    {
      target: [204.35, 2.41, 316.85],
      offset: [-18.5, 0.25, 0],
      span: 14.7,
      minHeight: 9.3,
      maxFov: 50,
      perspective: true,
      yawLimit: 15,
    },
    [
      "沿卵石镶边的石板路穿过树林，尽头是翘檐的逸栖亭。亭旁有石桌和石凳。亭址暂按图书馆与德忠楼之间的林地示意。",
      "A winding, pebble-edged path leads to Yiqi Pavilion and a stone table with seats. The location in the grove between the library and Dezhong Building is approximate.",
    ],
    5.9,
  );
  // Face the covered walk from the north and the rotated lakeside block from the west.
  const dormAngles: Partial<Record<number, CampusPose["offset"]>> = {
    4: [24, 94, -46],
    6: [-59, 78, 17],
  };
  for (const parent of ["residences", "international-life"]) {
    for (const [number, x, y, z] of stop(parent).dorms!) {
      add(
        parent,
        "dorm-" + number,
        `宿舍 ${number} 栋`,
        `Residence ${number}`,
        aerial(
          [x, y / 2, z],
          number >= 10 ? 78 : 72,
          dormAngles[number] ?? [24, 80, 54],
        ),
        [
          `校图标注的 ${number} 号宿舍楼。`,
          `Residence ${number} on the campus map.`,
        ],
        y,
      );
    }
  }
  stop("dorm-4").closeup = {
    label: zh ? "走进连廊" : "Covered walk",
    target: [242.43, 1.98, 74.46],
    offset: [-0.5, -0.1, -8.4],
    span: 8.4,
    minHeight: 5.2,
    maxFov: 57,
    perspective: true,
    yawLimit: 7,
    pitchLimit: 7,
  };
  return {
    areas,
    overview: {
      id: "overview",
      label: zh ? "校园全景" : "Campus overview",
      description: zh
        ? "点黄点进入分区或近看地标。圆形箭头指向画面外或被遮挡的地点，点击即可前往。"
        : "Select a yellow dot to explore. Round arrows point to places out of sight. Select one to go there.",
    },
    landmarks: areas
      .flatMap(({ id }) => views.filter((view) => view.area === id))
      .map((view) => ({
        ...view,
        url: path(`/campus-preview/guiyang-${view.zone}.glb`),
      })),
    id: "guiyang",
    school: zh ? "贵阳一中" : "Guiyang No. 1 High School",
    caption: zh
      ? "贵阳一中 · 观山湖校区全景"
      : "Guiyang No. 1 High School · Guanshanhu campus",
    alt: zh
      ? "俯瞰微缩校园，红砖教学楼围合中心广场，两侧有田径场和椭圆体育馆，山麓有丫丫湖"
      : "Aerial campus miniature with red-brick teaching buildings around Central Square, two tracks, an oval gym and Yaya Lake by the wooded slope",
    model: path("/campus-preview/guiyang-yizhong.glb"),
    poster: path("/campus-preview/guiyang-yizhong.webp"),
  } as const;
}
