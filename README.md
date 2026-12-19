# 贵阳一中 · 观山湖校区 3D 导览

从南明门到丫丫湖，浏览 5 个分区、22 个地标。中文首页位于 `/`，英文首页位于 `/en/`。本项目是校园示意模型，建筑尺度、地形和部分细节为近似值。图文依据与存疑处见[参考资料](docs/guanshanhu/references.md)。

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

## 代码与资源

- [frontend/](frontend/) 使用 Next.js、React、TypeScript 和 Astryx。Three.js 按需加载，优先使用 WebGPU，可回退至 WebGL 2。进入校园漫游页时检测浏览器功能。两种图形接口均不可用或缺少必要功能时，进入中英文兼容性提示页，可重新检测或查看静态全景。
- [3d-render/](3d-render/README.md) 是使用 Python 标准库的离线建模程序。坐标、生成步骤和各建筑对应的模块见目录说明。
- [frontend/public/campus-preview/](frontend/public/campus-preview/) 包含一份全景、四份分区近景和一张透明海报。详见[资源映射](docs/assets.md)和[导览交互说明](frontend/src/scenes/SPEC.md)。

打开导览前不请求模型、海报或渲染模块。进入后先显示校园全景，选择分区可以浏览地标，点选地标才下载对应近景。同一分区模型内的镜头切换复用已加载的资源。全景与海报合计上限 2 MiB，每份近景上限 1.5 MiB。

## 重建模型

在仓库根目录执行。首次生成海报前需安装 Playwright Chromium，Linux 上还需具备 Chromium 的系统运行库。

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

该命令先构建静态站点，再通过临时本地服务器运行 Playwright。已有最新导出时，可在 `frontend/` 运行 `bun run test:e2e` 跳过构建。

正常导览使用 Chromium 默认的图形能力，覆盖独立页直达、主题切换、刷新、后退、英文桌面键盘与点击、中文手机触控、分区与地标跳转、按需加载、近景重试和返回。另模拟图形能力不可用或缺少必要浏览器功能，检查中英文提示页、重新检测及静态全景。

## CI 与 GitHub Pages

[站点工作流](.github/workflows/site.yml) 在推送到 `main` 或创建、更新目标为 `main` 的 PR 时运行，也支持手动触发。检查包括类型、ESLint、单元测试、Chromium E2E 和导出资源校验。`pixi run e2e` 会构建一次，部署直接使用已通过测试的 `frontend/out/`。

首次发布前，在[仓库 Pages 设置](https://github.com/gyyz-3d/gyyz-3d.github.io/settings/pages)中将 **Build and deployment → Source** 选为 **GitHub Actions**。建议将 `github-pages` 环境的部署分支限制为 `main`。

仅推送到 `main` 或手动从 `main` 运行时才会上传并部署站点。预期地址为 [https://gyyz-3d.github.io/](https://gyyz-3d.github.io/)。无需额外的发布分支或个人令牌。
