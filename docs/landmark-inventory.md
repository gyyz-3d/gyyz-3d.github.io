# 观山湖地标与坐标索引

当前导览共有 **5 区 65 站**，名称、顺序与相机以[场景数据](../frontend/src/scenes/guiyang-campus.ts)为准。下表按最初 22 站的历史基线组织，另列[其余 43 站](#其余-43-站)的 ID。近景列对应[资源文件后缀](assets.md)。

按[建模坐标约定](../3d-render/README.md)，圆括号为平面位置 (x, z)，来自模型局部原点变换或标签投影。方括号为原镜头目标 [x, y, z]，不是相机位置。坐标采用模型单位，不能换算为实地距离。桌面和手机的[验收方法](guanshanhu/refinement.md)另列，实地位置尚未逐一核验。

## 生活区 life

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 丫丫湖光 `lake` | north | 俯视目标 [325, 8, 42]。从西岸雕塑望向 9 栋东侧教师宿舍 (340, −16) |
| 学生宿舍 `residences` | residences | 1–9 栋见下。4 栋的白柱连廊通向门牌 [242.43, 2.93, 74.46] |
| 学生食堂 `dining` | services | 北、南两段建筑 (89, 79)、(92, 132)。第二食堂挂牌门框约 [96.21, 5.93, 99.22]，外梯镜头 [101, 3.52, 105.04] |
| 校史墙与模范门 `history` | history | 校史墙沿坡道延伸，原站 [106, 0.65, 176]。模范门即三号门 [58, 0.72, 172] |

楼号沿用场景的 `dorms` 标签，取景时需下移至楼体。1–3 栋依次为 (177, 88)、(174, 47)、(240, 43)，4–6 栋为 (243, 84)、(247, 122)、(297, 136)，7–9 栋为 (353, 145)、(229, 0)、(283, -7)。

- [长虹博雅](../3d-render/guanshanhu/boya.py) `changhong-boya` 使用 `boya` 近景。1 栋南侧椭圆草坪中央为花廊 (181, 120.2) 和坐像 (181, 129)。
- [校园超市](../3d-render/guanshanhu/dining.py) `campus-supermarket` 位于校史墙对面，店招约 [92.88, 3.3, 153.64]。转角第三食堂 `hall-3` 门牌约 [110.73, 2.28, 143.33]。学生食堂、超市、[医疗站](../3d-render/guanshanhu/clinic.py) (205, 176) 与中山门入口共用 `services`。第二、第三食堂的挂牌仅用于定位入口。
- [校史墙](../3d-render/guanshanhu/history.py)与[模范门](../3d-render/guanshanhu/mofan.py)共用独立的 `history` 近景。

## 西运动区 west

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 体育馆与大夏体育馆 `sport` | sport | 大夏体育馆 (122, 384)，椭圆形体育馆与游泳馆共用建筑 (117, 477)，外梯 [118.4, 9.8, 440] |
| 大田径场 `west` | sport | 场内足球场 (116.5, 273)，南端旗杆 `west-flags` [120.05, 7.8, 341.2]，两侧看台。校旗特写 [117.28, 16.29, 339.93] |

见 [sports.py](../3d-render/guanshanhu/sports.py) 的 `field_house`、`oval_hall`、`build` 和 `track`。按[参考资料](guanshanhu/references.md)的合馆说明，游泳馆可从北侧、体育馆从南侧看外观，室内分界及入口未知。

## 教学文艺 study

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 中心广场 `entrance` | plaza | 南明门即一号门，题名石 (287.70, 552.29)。旗台 `plaza-flags` (288.56, 527.57)。校旗特写 [289.6, 17.13, 527.66] |
| 逸群楼 `admin` | plaza | 行政办公楼 [290.66, 8.4, 468]，点「近看通道」从南侧平台望向两侧浮雕与正本书院 |
| 高三组团 · 德忠楼 `dezhong` | courts | 楼名及北院羽毛球场，沿用本站楼名、球场镜头 |
| 高二组团 · 其毅楼 `courts` | courts | 北院球场与东侧玻璃连廊，楼名和球场可分别取景 |
| 玻璃连廊 `skybridge` | courts | 其毅楼至森璕楼三层通道 [402, 9.1, 473.5]，与国际部入口连廊分开 |
| 高一组团 · 森璕楼 `senxun` | courts | 北院球场及台阶，沿用本站楼名、球场镜头 |
| 科技艺术馆 `science` | hill | 双穹顶建筑，双柱山形门廊 [383, 11.4, 404] |
| 音乐厅 `music` | hill | 斜拉雨篷 [479, 9, 429] |
| 正本书院 `academy` | garden | 池畔全景 [303.1, 5.32, 415.6]。点「近看方亭」看灰瓦、门内方灯与右起「正本書院」匾 [303.03, 6.11, 414.2] |
| 图书馆 `library` | centenary | 正面 [204.58, 6, 269.21]，百年之娇雕塑 (195.67, 267.81) |

- 春华秋实 `spring-fruit` 是中心广场的子站，独立加载 `spring-fruit`。从南侧看池心铜色石榴 [288.33, 3.56, 534.4]，两侧有喷泉和红拱桥。
- 毓翠山 `yucui` 与科技艺术馆、音乐厅共用 `hill`。山径近景 [310, 30.5, 226.4]。
- 百年之娇 `centenary` 与图书馆共用 `centenary`。从田径场一侧面向图书馆看银带雕塑 [195.67, 4.38, 267.81]。
- 逸栖晓月 `yiqi` 从草地望向林间的亭子 (205, 318)。亭身按六角形示意，与正本书院的方亭分开建模。
- 筑光早樱 `zhuguang` 沿步道 (555.5, 402) 望向花树、圆形树池与栏杆。两处位置均按[翠山八景资料](guanshanhu/references.md#翠山八景)推估，仍待实地核对。

正本书院下有四个子站。苾园桃李独立加载 `bi-garden`，其余三站与书院共用 `garden`。进入书院后可点选，也可搜索或直接打开中英文地标链接。

| 书院子站 | 观察位置与镜头目标 |
| --- | --- |
| 苾园桃李 `bi-garden` | 在逸群楼一侧隔校道正对月门，门内石台上有盆景。面向月门，右侧为方亭和正本书院。门前取景点 [291, 3.39, 431.33]，扇匾从左向右读作「苾园」 |
| 百年之根 `centenary-roots` | 从池边看向 [294.38, 3.32, 421.45]，树下立石在左，亭前叠瀑在右 |
| 李端棻雕像 `li-duanfen` | 正面看斜持卷册的铜像和基座 [310.55, 2.64, 425.59]。点「近看铜像」转向侧前方 [310.51, 3.36, 425.78]，分享地址不变 |
| 方亭 `pavilion` | 从书院沿栈道望向 [297.5, 5.3, 415.1] |

[architecture.py](../3d-render/guanshanhu/architecture.py) 的 `plaza` 和 `spring_fruit` 共用原点 (291, 458)，旋转 0.035 弧度。[west.py](../3d-render/guanshanhu/west.py) 的 `library` 将雕塑放在图书馆立面局部 (0, 20.35)。楼名、年级与院内场地的证据强度见[参考资料](guanshanhu/references.md)的教学组团及北院说明。

## 东运动区 east

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 小田径场 `east` | east-sport | 足球场 (551, 487)，与外圈跑道共用场地。可向东看篮球场及两栋推估新楼 |
| 篮球场 `basketball` | east-sport | 下沉球场、台阶及栏杆，栏杆镜头 [594, -0.35, 465] |
| 网球场 `south-courts` | east-sport | 南弯道外侧球场组 [538.49, 1.05, 562.78] |

见 [landscape.py](../3d-render/guanshanhu/landscape.py) 的 `EAST_TRACK` 与 [sports.py](../3d-render/guanshanhu/sports.py) 的 `east_grounds`。球场排布为模型示意，不据此给单片场地编号。

## 国际部 intl

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 国际部内院 `international` | intl | 入口连廊 [589.919, 2.98, 379.348] 与内院题字 [650, 9.35, 342] |
| 五、六食堂 `international-dining` | intl | 第五食堂可看建筑外观 [568, 8, 355]，第六食堂可看二楼外梯 [582.2, 3, 367.71] |
| 国际部宿舍 `international-life` | intl | 10 栋 (643, 298)，11 栋 (653, 256)，取自楼号标签 |

见 [international.py](../3d-render/guanshanhu/international.py) 与[参考资料](guanshanhu/references.md)的国际部说明。门廊题字与内院题字位于不同位置。外教楼 `intl-services` 位于五食堂北侧、宿舍西侧 (599, 306)，面向底层柱廊时左侧为洗衣房，右侧为超市，模型门面宽度比为 1∶2。生活区的教师宿舍 `faculty-residence` 在湖北岸。

## 其余 43 站

| 分区 | 原站 + 其余站点 | 其余站点 ID |
| --- | --- | --- |
| 生活区 | 4 + 18 | `faculty-residence`、`clinic`、`changhong-boya`、`campus-supermarket`、`hall-3`、`hall-2`、`history-wall`、`mofan`、`zhongshan-gate`、`dorm-1` 至 `dorm-9` |
| 西运动区 | 2 + 6 | `gym`、`pool`、`daxia-gym`、`west-flags`、`west-football`、`shiyuan-gate` |
| 教学文艺 | 10 + 11 | `yucui`、`yiqi`、`zhuguang`、`nanming`、`spring-fruit`、`plaza-flags`、`bi-garden`、`centenary-roots`、`li-duanfen`、`pavilion`、`centenary` |
| 东运动区 | 3 + 2 | `east-football`、`daxia-gate` |
| 国际部 | 3 + 6 | `intl-services`、`intl-gate`、`hall-5`、`hall-6`、`dorm-10`、`dorm-11` |

## 校门及待核事项

[gates.py](../3d-render/guanshanhu/gates.py) 在 `east-sport`、`services` 和 `sport` 中分别生成以下三座示意门楼的远近景。[校门编号资料](guanshanhu/references.md)给出相对位置，路端只用于布置入口示意。补建写实门楼前需核对正面、侧面、题字与尺度。

| 校门 | 模型门楼中心 (x, z) | 证据边界 |
| --- | --- | --- |
| 二号门 · 大夏门 | (500, 586) | 代码标为第二门，位于小田径场和森璕楼之间的纵路南端，与大夏体育馆分处两侧 |
| 四号门 · 中山门 | (54, 44) | 按食堂北端、西北道路推断，需核对门址 |
| 五号门 · 师院门 | (50, 475) | 道路注释指向五号门，门名仅据图二，牌匾和精确位置待核 |

- 生活区需核对第一食堂具体入口，9 栋东侧教师宿舍单独标注，不编学生宿舍楼号。
- 教学区需核对德忠楼外墙原牌及三个北院球场分布。年级按校图展示，不作为永久楼名。
- 国际部需核对第五食堂一层范围、外教楼店面细节及丘成桐少年班独立楼界。入口门洞位置为示意。
