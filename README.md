# 贵阳一中 · 观山湖校区 3D 导览

从南明门到丫丫湖，浏览 5 个分区、55 个地标。中文首页位于 `/`，英文首页位于 `/en/`。本项目是校园示意模型，建筑尺度、地形和部分细节为近似值。图文依据与存疑处见[参考资料](docs/guanshanhu/references.md)。

「首页」和「校园漫游」使用独立路由。可直接分享中文 `/tour/` 或英文 `/en/tour/`。切换语言会打开对应页面。主题默认跟随系统，手动切换后保存在当前浏览器。深色模式调整网页、地图背景和控件，保留秋色模型的原有光照。

## 本地启动

仓库使用 [Pixi](https://pixi.sh/) 统一管理 Python 3.13 和 [Bun 1.4.5](https://prefix.dev/channels/github-releases/packages/bun)。`pixi.lock` 包含 Apple Silicon macOS 和 Linux x64 两个平台。Bun 在 `frontend/` 中使用独立的 `bun.lock`。

在仓库根目录执行以下命令，打开终端输出的本地地址。

```sh
pixi install --locked
pixi run setup
pixi run dev
```

模型和海报已纳入版本管理。日常前端开发可以直接启动，无需先生成模型。只修改前端时，也可以在 `frontend/` 中用 Bun 执行 `bun install --frozen-lockfile` 和 `bun run dev`。

首页的微信二维码在启动开发服务器和构建静态站点时自动生成。更新联系人时，将[微信链接](frontend/scripts/wechat-url.txt)替换为新名片解码得到的完整公开链接，执行 `pixi run generate-wechat-qr` 即可单独生成。脚本将 [Simple Icons 微信标志](https://simpleicons.org/?q=wechat)嵌入 SVG，再导出高清 PNG，并校验两种尺寸的扫码内容。生成文件位于 `frontend/public/contact/`，无需提交。更换链接后还应使用微信确认联系人身份。

## 代码与资源

- [frontend/](frontend/) 使用 Next.js、React、TypeScript 和 Astryx。Three.js 按需加载，优先使用 WebGPU，可回退至 WebGL 2。进入校园漫游页时检测浏览器功能。两种图形接口均不可用或缺少必要功能时，进入中英文兼容性提示页，可重新检测或查看静态全景。
- [3d-render/](3d-render/README.md) 使用 Python 标准库离线建模，再通过 Bun 和 meshoptimizer 压缩几何数据。坐标、生成步骤和各建筑对应的模块见目录说明。
- [frontend/public/campus-preview/](frontend/public/campus-preview/) 包含一份全景、四份分区近景和一张透明海报。详见[资源映射](docs/assets.md)和[导览交互说明](frontend/src/scenes/SPEC.md)。

全景先显示五个分区。点击黄点，或对准它滚轮放大、双指张开，即可逐级进入分区、地标和下属设施。例如进入生活区后点开学生宿舍，才会看到各栋楼号。点左上角返回或缩小可回到上一级。键盘 `+`、`-` 和工具栏缩放以画面中心为准。

点右上角搜索旁的眼睛按钮，可统一隐藏或恢复黄点、箭头、地点名称和宿舍楼号。当前浏览器会记住选择，中英文页面共用，分享链接不包含此偏好。

在漫游页右上角按中英文名称、简称、拼音、首字母或别名搜索，例如“模范门”“三号门”“mfm”。回车前往，Esc 收起。右上角可复制当前预设链接，支持系统分享的设备还可直接分享。分区示例为 `/tour/#zone=life`，地标示例为 `/en/tour/#landmark=mofan`。刷新和切换语言恢复预设，只在切换目的地时更新地址，旋转角度和缩放倍率不写入链接。参见[地标清单与待核项目](docs/landmark-inventory.md)。

打开导览前不请求模型、海报或渲染模块。普通入口打开校园全景。分区浏览和搜索不下载近景，点选地标或打开地标链接后才加载对应文件。本次漫游中已到访的近景会保留在内存里，最多四份。重置全景或离开漫游页会释放它们。每份 GLB 的传输上限为 640 KiB，海报上限为 160 KiB。浏览器需支持 WebAssembly 以解码模型。

## 重建模型

完成上方的依赖安装后，在仓库根目录执行。首次生成海报前需安装 Playwright Chromium，Linux 上还需具备 Chromium 的系统运行库。

```sh
pixi run browser
pixi run render
pixi run poster
```

`render` 在所有模型通过体积和几何预算检查后替换五个 GLB。只需试渲染时可用 `pixi run render --output /tmp/gyyz-preview` 指定其他目录。`poster` 从前端公开目录读取全景，使用导览的初始相机与光照生成 1200 × 800 透明 WebP。

## 检查与静态导出

```sh
pixi run check
pixi run build
pixi run verify-assets
```

`check` 执行 TypeScript、ESLint 和 Bun 单元测试。`verify-assets` 对比导出的六个资源与源文件，无需启动浏览器。

静态文件输出到 `frontend/out/`，适用于域名根路径。静态托管时保留 `.nojekyll` 与 `_next/`。站点运行无需 Python 或后端服务。

### 端到端测试

首次运行前执行 `pixi run browser` 安装 Chromium。Linux 上还需要 Chromium 的系统运行库。

```sh
pixi run e2e
```

该命令先构建静态站点，再通过临时本地服务器运行 Playwright。

正常导览使用 Chromium 默认的图形能力，覆盖独立页直达、主题切换、刷新、后退、英文桌面键盘与点击、中文手机触控、分区与地标跳转、按需加载、近景重试和返回。另模拟图形能力不可用或缺少必要浏览器功能，检查中英文提示页、重新检测及静态全景。

### 加载性能

首次使用前运行 `pixi run browser` 安装 Chromium。在仓库根目录选择以下任一命令，每次评估都会自动构建静态站点。

```sh
pixi run benchmark
SLOW_GLB=1 pixi run benchmark
```

需要截图时，在命令后追加路径前缀，例如 `pixi run benchmark /tmp/campus`。相对路径以 `frontend/` 为基准。

脚本分别用桌面和手机模拟窗口测试五次，每次使用新的浏览器上下文，关闭镜头过渡。输出导航至全景就绪、点击至南明广场就绪、切到德忠楼和返回南明广场的耗时中位数，以及各阶段的模型请求次数和字节数。就绪以网页的 `ready` 状态为准，未测量 GPU 完成显示的时间。`SLOW_GLB=1` 只对 GLB 响应增加 50 毫秒和按 10 Mbit/s 计算的整包传输等待，其他资源仍从本机加载。
