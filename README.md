# 贵阳一中 · 观山湖校区 3D 导览

从南明门到丫丫湖，浏览 5 个分区、22 个地标。中文首页位于 `/`，英文首页位于 `/en/`。本项目是校园示意模型，建筑尺度、地形和部分细节为近似值。图文依据与存疑处见[参考资料](docs/guanshanhu/references.md)。

## 本地启动

仓库使用 [Pixi](https://pixi.sh/) 统一管理 Python 3.13 和 [Bun 1.4.5](https://prefix.dev/channels/github-releases/packages/bun)。`pixi.lock` 包含 Apple Silicon macOS 和 Linux x64 两个平台。Bun 在 `frontend/` 中使用独立的 `bun.lock`。

在仓库根目录执行以下命令，打开终端输出的本地地址。

```sh
pixi install --locked
pixi run setup
pixi run dev
```

模型和海报已纳入版本管理。日常前端开发可以直接启动，无需先生成模型。只修改前端时，也可以在 `frontend/` 中用 Bun 执行 `bun install --frozen-lockfile` 和 `bun run dev`。

## 代码与资源

- [frontend/](frontend/) 使用 Next.js、React、TypeScript 和 Astryx。Three.js 按需加载，优先使用 WebGPU，可回退至 WebGL 2。两者都不可用时显示静态海报。
- [3d-render/](3d-render/README.md) 是使用 Python 标准库的离线建模程序。坐标、生成步骤和各建筑对应的模块见目录说明。
- [frontend/public/campus-preview/](frontend/public/campus-preview/) 包含一份全景、四份分区近景和一张透明海报。详见[资源映射](docs/assets.md)和[导览交互说明](frontend/src/scenes/SPEC.md)。

打开导览前不请求模型、海报或渲染模块。进入后先显示校园全景，选择分区可以浏览地标，点选地标才下载对应近景。同一分区模型内的镜头切换复用已加载的资源。全景与海报合计上限 2 MiB，每份近景上限 1.5 MiB。

## 重建模型

在仓库根目录执行。首次生成海报或运行浏览器测试前需安装 Playwright Chromium，Linux 上还需具备 Chromium 的系统运行库。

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
pixi run e2e
```

`check` 执行 TypeScript、ESLint 和 Bun 单元测试。浏览器测试会在本机临时启动静态文件服务器，验证中英文入口、资源一致性、镜头切换、触控、键盘、加载失败和降级。具备 WebGPU 的设备可另运行 `SITE_TEST_WEBGPU=1 pixi run e2e`。

静态文件输出到 `frontend/out/`，适用于域名根路径。静态托管时保留 `.nojekyll` 与 `_next/`。站点运行无需 Python 或后端服务。
