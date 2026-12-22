# 观山湖校区地标与设施清点

以提交 `747e94f` 的 5 区 22 站为基线，记录扩充前已有的模型、镜头和证据缺口。当前站点和顺序以[场景数据](../frontend/src/scenes/guiyang-campus.ts)为准。表内每行对应一个原站，关联设施可单独取景，同物异名共用目的地。近景列对应[资源映射](assets.md)中的文件后缀。

按[建模坐标约定](../3d-render/README.md)，圆括号为平面位置 (x, z)，来自模型局部原点变换或标签投影。方括号为原镜头目标 [x, y, z]，不是相机位置。坐标采用模型单位，不能换算为实地距离。已检查中文桌面和英文手机模拟视角，尚未实地核验。

## 生活区 life

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 丫丫湖 `lake` | north | 俯视目标 [325, 8, 42]。从西岸雕塑望向 9 栋东侧教师宿舍 (340, −16) |
| 学生宿舍 `residences` | north | 1–9 栋见下。东南路口另有医疗站实体 (205, 176) |
| 学生食堂 `dining` | north | 北、南两段建筑 (89, 79)、(92, 132)。第二食堂挂牌门框约 [96.21, 5.93, 99.22]，外梯镜头 [101, 3.52, 105.04] |
| 校史墙与模范门 `history` | sport | 校史墙沿坡道延伸，原站 [106, 0.65, 176]。模范门即三号门 [58, 0.72, 172] |

楼号沿用场景的 `dorms` 标签，取景时需下移至楼体。1–3 栋依次为 (177, 88)、(174, 47)、(240, 43)，4–6 栋为 (243, 84)、(247, 122)、(297, 136)，7–9 栋为 (353, 145)、(229, 0)、(283, -7)。

模型依据见 [landscape.py](../3d-render/guanshanhu/landscape.py) 的 `north`、`dining`、`dining_stair`、`dining_door`，以及 [history.py](../3d-render/guanshanhu/history.py) 和 [mofan.py](../3d-render/guanshanhu/mofan.py)。挂牌入口由楼梯局部坐标正侧门框换算，不能据此推定整栋用途。

## 西运动区 west

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 体育馆与大夏体育馆 `sport` | sport | 大夏体育馆 (122, 384)，椭圆形体育馆与游泳馆共用建筑 (117, 477)，外梯 [118.4, 9.8, 440] |
| 大田径场 `west` | sport | 场内足球场 (116.5, 273)，南端旗杆 [120.05, 7.8, 341.2]，两侧看台 |

见 [sports.py](../3d-render/guanshanhu/sports.py) 的 `field_house`、`oval_hall`、`build` 和 `track`。按[参考资料](guanshanhu/references.md)的合馆说明，游泳馆可从北侧、体育馆从南侧看外观，室内分界及入口未知。

## 教学文艺 study

| 原站 | 近景 | 关联设施与定位 |
| --- | --- | --- |
| 中心广场 `entrance` | plaza | 南明门即一号门，题名石 (287.70, 552.29)。春华秋实 [288.33, 3.56, 534.4]，池两侧有红拱桥和喷泉，旗台 (288.56, 527.57) |
| 逸群楼 `admin` | plaza | 行政办公楼 [290.66, 8.4, 468]，点「近看通道」从南侧平台望向两侧浮雕与正本书院 |
| 高三组团 · 德忠楼 `dezhong` | courts | 楼名及北院羽毛球场，沿用本站楼名、球场镜头 |
| 高二组团 · 其毅楼 `courts` | courts | 北院球场与东侧玻璃连廊，楼名和球场可分别取景 |
| 玻璃连廊 `skybridge` | courts | 其毅楼至森璕楼三层通道 [402, 9.1, 473.5]，与国际部入口连廊分开 |
| 高一组团 · 森璕楼 `senxun` | courts | 北院球场及台阶，沿用本站楼名、球场镜头 |
| 科技艺术馆 `science` | hill | 双穹顶建筑，双柱山形门廊 [383, 11.4, 404] |
| 音乐厅 `music` | hill | 斜拉雨篷 [479, 9, 429] |
| 正本书院 `academy` | hill | 匾额作正本書院。方亭 [287.8, 6.1, 414.5]、木栈道与叠瀑 |
| 图书馆 `library` | hill | 正面 [204.58, 6, 269.21]，百年之娇雕塑 (195.67, 267.81) |

毓翠山 `yucui`、方亭 `pavilion` 和百年之娇 `centenary` 共用 `hill`。山径近景 [313, 29, 229]，方亭从书院沿栈道望向 [283.5, 5.3, 415.1]，雕塑从图书馆门口回望 [195.67, 4.38, 267.81]。

[architecture.py](../3d-render/guanshanhu/architecture.py) 的 `plaza` 以 (291, 458) 为原点，旋转 0.035 弧度。[west.py](../3d-render/guanshanhu/west.py) 的 `build` 将雕塑放在图书馆立面局部 (0, 20.35)。楼名、年级与院内场地的证据强度见[参考资料](guanshanhu/references.md)的教学组团及北院说明。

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
| 国际部内院 `international` | courts | 入口连廊 [589.919, 2.98, 379.348] 与内院题字 [650, 9.35, 342] |
| 五、六食堂 `international-dining` | courts | 第五食堂可看建筑外观 [578, 5, 366]，第六食堂可看二楼外梯 [582.2, 3, 367.71] |
| 国际部宿舍 `international-life` | courts | 10 栋 (643, 298)，11 栋 (653, 256)，取自楼号标签 |

见 [international.py](../3d-render/guanshanhu/international.py) 与[参考资料](guanshanhu/references.md)的国际部说明。门廊题字与内院题字位于不同位置。外教楼 `intl-services` 位于五食堂北侧、宿舍西侧 (599, 306)，面向底层柱廊时左侧为洗衣房，右侧为超市，模型门面宽度比为 1∶2。生活区的教师宿舍 `faculty-residence` 在湖北岸。

## 新增目的地

共复用 22 个原站和 35 个独立视角，覆盖 57 个可搜索地标。

| 分区 | 原站 + 新增 | 新增 ID |
| --- | --- | --- |
| 生活区 | 4 + 15 | `faculty-residence`、 `clinic`、`hall-2`、`history-wall`、`mofan`、`zhongshan-gate`、`dorm-1` 至 `dorm-9` |
| 西运动区 | 2 + 6 | `gym`、`pool`、`daxia-gym`、`west-flags`、`west-football`、`shiyuan-gate` |
| 教学文艺 | 10 + 6 | `yucui`、`nanming`、`spring-fruit`、`plaza-flags`、`pavilion`、`centenary` |
| 东运动区 | 3 + 2 | `east-football`、`daxia-gate` |
| 国际部 | 3 + 6 | `intl-services`、`intl-gate`、`hall-5`、`hall-6`、`dorm-10`、`dorm-11` |

## 校门及待核事项

基线的 [landscape.py](../3d-render/guanshanhu/landscape.py) 第 293–309 行已经生成以下三座示意门楼。[校门编号资料](guanshanhu/references.md)给出相对位置，路端只用于布置入口示意。补建写实门楼前需核对正面、侧面、题字与尺度。

| 校门 | 模型门楼中心 (x, z) | 证据边界 |
| --- | --- | --- |
| 二号门 · 大夏门 | (500, 586) | 代码标为第二门，位于小田径场和森璕楼之间的纵路南端，与大夏体育馆分处两侧 |
| 四号门 · 中山门 | (54, 44) | 按食堂北端、西北道路推断，需核对门址 |
| 五号门 · 师院门 | (50, 475) | 道路注释指向五号门，门名仅据图二，牌匾和精确位置待核 |

- 生活区需核对第一食堂具体入口，9 栋东侧教师宿舍单独标注，不编学生宿舍楼号。
- 教学区需核对德忠楼外墙原牌及三个北院球场分布。年级按校图展示，不作为永久楼名。
- 国际部需核对第五食堂一层范围、外教楼店面细节及丘成桐少年班独立楼界。入口门洞位置为示意。
