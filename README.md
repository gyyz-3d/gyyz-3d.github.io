# 贵阳一中 · 观山湖校区与杏坛巷老校区 3D 导览

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

从南明门走到丫丫湖畔，或过一中桥，回到南明河畔的杏坛巷 1 号。两个校区均为示意模型，建筑尺度、地形和部分细节为近似值。老校区依据老照片推测复原 2005 年前后的面貌。下表校区名链接到各自的图文依据与待核项目。

| 校区 | 导览范围 | 中文首页与漫游 | 英文首页与漫游 |
| --- | --- | --- | --- |
| [观山湖](docs/guanshanhu/references.md) | 5 个分区、63 处地标 | `/`、`/tour/` | `/en/`、`/en/tour/` |
| [杏坛巷老校区](docs/xingtan/references.md) | 4 个分区、17 处地标 | `/old/`、`/old/tour/` | `/en/old/`、`/en/old/tour/` |

在首页切换校区可预览对应插画，再点击“进入 3D 导览”。首页和漫游页顶部的“校园漫游”菜单都能直接进入任一校区的全景。切换语言保留当前校区和预设视角。主题默认跟随系统，手动切换后保存在当前浏览器。深色模式调整网页、地图背景和控件，保留模型的原有光照。

## 吴昊俣的观山湖校区模型与沙盒游戏

[吴昊俣（@qualiawu）](https://github.com/qualiawu) 的[原始工程与游戏](https://github.com/gyyz-3d/-/tree/4f8399ed70a821bdfc821159bc07b999f20a32a5)由原仓库提供。本站仅分发独立生成的导览资源。

- [建模.html](https://github.com/gyyz-3d/-/blob/4f8399ed70a821bdfc821159bc07b999f20a32a5/建模.html) 内嵌校园模型，下载后可用支持 WebGL 2 的浏览器打开。
- [贵阳一中.blend](https://github.com/gyyz-3d/-/blob/4f8399ed70a821bdfc821159bc07b999f20a32a5/贵阳一中.blend) 是可编辑的 Blender 工程，保留场景分组、灯光和相机。
- [沙盒游戏.dmg](https://github.com/gyyz-3d/-/blob/4f8399ed70a821bdfc821159bc07b999f20a32a5/沙盒游戏.dmg) 包含 macOS 应用「贵阳一中 · 自由漫步」及其角色、路径和音效资源。

本站参考吴昊俣的总图与东区扩建轮廓，在现有模型生成器中重建两栋新楼。进入小田径场后选择「向东看新楼」，可从跑道望向下沉球场和新楼。详见[资料依据](docs/guanshanhu/references.md#东区扩建推估)和[建模与性能验收记录](docs/guanshanhu/refinement.md)。

原仓库未附单独的许可文件。如需复用这些作品，请先向作者确认授权范围。

## 本地启动

仓库使用 [Pixi](https://pixi.sh/) 统一管理 Python 3.13 和 [Deno 2.9](https://deno.com/)。`pixi.lock` 包含 Apple Silicon macOS 和 Linux x64 两个平台。前端依赖锁定在 `frontend/deno.lock`，无需全局安装 Deno 或 Node.js。

在仓库根目录执行以下命令，打开终端输出的本地地址。

```sh
pixi install --locked
pixi run setup
pixi run dev
```

前端任务由 `frontend/deno.json` 定义。`pixi run setup` 以冻结模式安装 npm 和 JSR 依赖。修改依赖后，先在仓库根目录运行 `pixi shell`，再进入 `frontend/` 运行 `deno install` 更新锁文件，连同清单一起提交。

Deno 运行 TypeScript 和 ESLint 来检查 Next.js 项目。单元测试使用 `Deno.test` 和 `@std/expect`，海报和统计测试使用 `Deno.bundle`。配置中的 `sloppy-imports` 用于解析省略扩展名的前端模块。

模型和海报已纳入版本管理。日常前端开发可以直接启动，无需先生成模型。只修改前端时，也可以在 `frontend/` 中用 Deno 执行 `deno install --frozen` 和 `deno task dev`。

首页的微信二维码在启动开发服务器和构建静态站点时自动生成。更新联系人时，将[微信链接](frontend/scripts/wechat-url.txt)替换为新名片解码得到的完整公开链接，执行 `pixi run generate-wechat-qr` 即可单独生成。脚本将 [Simple Icons 微信标志](https://simpleicons.org/?q=wechat)嵌入 SVG，再导出高清 PNG，并校验两种尺寸的扫码内容。生成文件位于 `frontend/public/contact/`，无需提交。更换链接后还应使用微信确认联系人身份。

## 代码与资源

- [frontend/](frontend/) 使用 Next.js、React、TypeScript 和 Astryx。Three.js 按需加载，优先使用 WebGPU，可回退至 WebGL 2。进入校园漫游页时检测浏览器功能。两种图形接口均不可用或缺少必要功能时，进入中英文兼容性提示页，可重新检测或查看静态全景。
- [3d-render/](3d-render/README.md) 使用 Python 标准库离线建模，再通过 Deno 和 meshoptimizer 压缩几何数据。坐标、生成步骤和各建筑对应的模块见目录说明。
- [frontend/public/campus-preview/](frontend/public/campus-preview/) 为每个校区保存一份全景和一张透明海报，另有观山湖十二份近景和杏坛巷四份近景。详见[资源映射](docs/assets.md)和[导览交互说明](frontend/src/scenes/SPEC.md)。

全景只显示分区黄点。点击黄点，或对准它滚轮放大、双指张开，即可逐级进入分区、地标和下属设施。例如在观山湖生活区点开学生宿舍，才会看到各栋楼号。选 4 栋可走进白柱连廊。1 栋南侧是长虹博雅，可近看花廊前的坐像。搜索「三号门超市」进入校园超市，点「看转角」可同时看到第三食堂入口。搜索「校旗」可前往西场旗杆或中心广场旗台，点「近看校旗」查看校徽和中英文校名。老校区分为河畔校门、教学区、田径场和体育馆区，可从一中桥走上桥面，在主楼前近看石榴雕塑。点左上角返回或缩小可回到上一级。键盘 `+`、`-` 和工具栏缩放以画面中心为准。

点右上角搜索旁的眼睛按钮，可统一隐藏或恢复黄点、箭头、地点名称和宿舍楼号。当前浏览器会记住选择，中英文页面共用，分享链接不包含此偏好。

在漫游页右上角按中英文名称、简称、拼音、首字母或别名搜索当前校区。观山湖可试“模范门”“三号门”“mfm”，老校区可试“一中桥”“yzq”。回车前往，Esc 收起。右上角可复制当前预设链接，支持系统分享的设备还可直接分享。分区示例为 `/tour/#zone=life`、`/old/tour/#zone=river`，地标示例为 `/en/tour/#landmark=mofan`、`/old/tour/#landmark=old-main`。刷新恢复预设，旋转角度和缩放倍率不写入链接。参见[观山湖地标清单](docs/landmark-inventory.md)和[老校区地标与镜头](frontend/src/scenes/old-campus.ts)。

打开导览前不请求模型、海报或渲染模块。普通入口打开校园全景。分区浏览和搜索不下载近景，点选地标或打开地标链接后才加载对应文件。本次漫游中已到访的近景会保留在内存里，观山湖最多十二份，杏坛巷最多四份。重置全景或离开漫游页会释放它们。[资源预算](docs/assets.md)规定全景和每个分区近景各自最多 90,000 个三角面。单份 GLB 的传输上限为 768 KiB，海报上限为 160 KiB。浏览器需支持 WebAssembly 以解码模型。

## 重建模型

完成上方的依赖安装后，在仓库根目录执行。首次生成海报前需安装 Playwright Chromium，Linux 上还需具备 Chromium 的系统运行库。

```sh
pixi run browser
pixi run render
pixi run poster
```

`render` 在两个校区的模型均通过体积和几何预算检查后替换十八份 GLB。试渲染可用 `pixi run render --output /tmp/gyyz-preview` 指定其他目录。全景变化时执行 `poster`，它始终从前端公开目录读取两份全景，使用各自的初始相机和导览光照生成两张 1200 × 800 透明 WebP。生成器和对应资源一并提交。

## 检查与静态导出

```sh
pixi run check
pixi run build
pixi run verify-assets
```

`check` 依次执行 `deno task typecheck`、`deno task lint`、`deno fmt --check` 和 `deno task test`。单独检查代码可运行 `pixi run lint`，写入格式化结果可运行 `pixi run fmt`。`verify-assets` 对比最新静态导出的二十份校园资源与源文件，无需启动浏览器。

静态文件输出到 `frontend/out/`，适用于域名根路径。静态托管时保留 `.nojekyll` 与 `_next/`。站点运行无需 Python 或后端服务。

### 端到端测试

首次运行前执行 `pixi run browser` 安装 Chromium。Linux 上还需要 Chromium 的系统运行库。

以下命令都会先构建静态站点，再通过临时本地服务器运行 Playwright。CI 直接复用已通过资源校验的静态产物。

| 命令 | 测试范围 | CI 运行时机 |
| --- | --- | --- |
| `pixi run e2e-smoke` | 6 个冒烟场景 | 目标为 `dev` 的 PR、在非 `main` 分支手动运行 |
| `pixi run e2e` | 全部场景和独立统计检查 | 目标为 `main` 的 PR、推送到 `main`、在 `main` 手动运行 |

冒烟测试覆盖首次访问与隐私偏好、地图缩放与地标层级、3D 不可用时的提示与恢复、杏坛巷双语搜索分享与校区切换、观山湖英文桌面漫游与近景重试、观山湖中文手机触控漫游。未配置访问统计时，首次访问场景只检查统计提示未出现。

`dev → main` 的 PR 从提交时起执行全量测试，合并后再次验证待发布的构建产物。直接推送到 `dev` 不触发 CI。

全量测试还遍历两校区的中英文地标和不同设备上的导览路线，覆盖独立页直达、主题切换、刷新、后退及静态全景等场景。正常导览使用 Chromium 默认的图形能力，手机交互使用触控模拟。

### 加载性能

首次使用前运行 `pixi run browser` 安装 Chromium。在仓库根目录选择以下任一命令，每次评估都会自动构建静态站点。

```sh
pixi run benchmark
SLOW_GLB=1 pixi run benchmark
```

需要截图时，在命令后追加路径前缀，例如 `pixi run benchmark /tmp/campus`。相对路径以 `frontend/` 为基准。

脚本评估两校的首页和专题页加载情况，并分别用桌面和手机模拟窗口测试两校的漫游路线五次，每次使用新的浏览器上下文，关闭镜头过渡。老校区测试一中桥和老校门之间的往返。观山湖校区先从全景进入中心广场，往返德忠楼，再经小田径场、篮球场和大田径场去校史墙与模范门。最后访问国际部外教楼和入口，返回德忠楼和小田径场。脚本记录各段的就绪耗时中位数、模型请求次数和字节数。就绪以网页的 `ready` 状态为准，未测量 GPU 完成显示的时间。`SLOW_GLB=1` 只对 GLB 响应增加 50 毫秒和按 10 Mbit/s 计算的整包传输等待，其他资源仍从本机加载。

另运行 `pixi run benchmark-flights` 可开启镜头过渡，采集全景至东区、东西区切换时的浏览器动画帧间隔，并检查飞行与停稳后的画布分辨率。桌面和模拟手机各访问五次，分别报告合并样本的中位数、95 分位数与最大值。详见[全校联调记录](docs/guanshanhu/refinement.md#全校联调)。

## 校园图志与自然搜索

首页保留校区插画和 3D 导览入口。打开「校园漫游」菜单中的「校园图志」，可按分区浏览地标或切换校区。首页页脚的「隐私」链接通往独立的统计偏好页。四个中英文专题由 [内容清单](frontend/src/content/guides.ts) 静态生成，正文和镜头来自现有场景。新增专题时同步核对两种语言、图源、地标 ID 和导出测试清单。开发和构建命令会生成预览图及二维码卡片，并解码验证目标地址。

模型改变后，在完成一次静态导出并安装浏览器的环境下，从 frontend 目录运行 `deno run -A scripts/capture-guides.mjs`。检查 src/content/photos 下的取景，再重新构建。专题图独立于校园模型和全景海报。

[统计设置和发布验收](docs/measurement.md) 说明可选的 Umami 统计、站长验证和年度曝光口径。公开仓库只保存空白模板。
