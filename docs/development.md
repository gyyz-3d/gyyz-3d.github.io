# 开发与发布

按[快速开始](../README.md#快速开始)安装依赖。除特别注明外，命令在仓库根目录执行。

## 环境与依赖

`pixi.lock` 锁定 Apple Silicon macOS 和 Linux x64 上的 Deno 2.9。前端任务见 [deno.json](../frontend/deno.json)，无需全局安装 Node.js 或 Deno。

- `pixi run setup` 按 `frontend/deno.lock` 冻结安装 npm 和 JSR 依赖。更新依赖时先进入 `pixi shell`，在 `frontend/` 执行 `deno install`，清单与锁文件一起提交。
- 仅开发前端时，在上述环境的 `frontend/` 里运行 `deno install --frozen` 和 `deno task dev`。Deno 运行 Next.js 工具链和测试，`sloppy-imports` 允许省略模块扩展名。
- 端到端测试、性能评估、海报和专题取景需要 Chromium。首次执行 `pixi run browser`。Linux 还需系统运行库，CI 使用 `pixi run browser --with-deps`。

## 检查与静态导出

```sh
pixi run check
pixi run build
pixi run verify-assets
```

`check` 依次检查 TypeScript、Deno lint、ESLint、格式及单元测试。单独运行可选 `pixi run lint` 或 `pixi run test`，格式化用 `pixi run fmt`。

`verify-assets` 比对[校园资源清单](../frontend/tests/campus-assets.mjs)与导出文件，并[检查静态页面](../frontend/tests/seo-export.mjs)的抓取规则、站点地图、双语互链、结构化数据和地标入口。检查只读取本次构建的产物和本地源文件，无法判断外部平台是否已收录或引用。

页面实质更新时，在[页面元数据](../frontend/src/site-metadata.ts)的 `revisions` 中维护中英文共用的修订日期。页面 `dateUpdate` 与站点地图 `lastmod` 共用该日期。无法确认时省略，重新构建时无需改动。

将 `frontend/out/` 的内容部署到域名根路径，保留 `.nojekyll` 与 `_next/`。站点无需后端。Pages 只在 `main` 推送或手动运行且验证成功后部署。发布前核对[站长验证、隐私偏好及曝光口径](measurement.md)。

## 端到端测试

本地任务先构建静态站点，再用临时服务器运行 Playwright。CI 复用已通过资源检查的导出产物。推送到 `dev` 不触发 CI。

| 命令 | 测试范围 | CI 运行时机 |
| --- | --- | --- |
| `pixi run e2e-smoke` | 6 个冒烟场景 | 目标为 `dev` 的 PR、在非 `main` 分支手动运行 |
| `pixi run e2e` | 全部场景和独立统计检查 | 目标为 `main` 的 PR、推送到 `main`、在 `main` 手动运行 |

冒烟测试覆盖首次访问与隐私偏好、地图缩放与地标层级、3D 不可用时的提示与恢复、杏坛巷双语搜索分享与校区切换、观山湖英文桌面漫游与近景重试、观山湖中文手机触控漫游。未配置访问统计时，首次访问场景只检查统计提示未出现。

全量测试覆盖两校区的中英文地标、直接打开预设、搜索分享、刷新与后退、主题、静态全景和无图形能力时的恢复。手机场景采用触控模拟，真机及读屏复核见[体验检查](site-review.md)。

## 模型与图片

- **模型更新**由 `gyyz-3d/model` 维护者在建模仓库中执行 `pixi run check` 和 `pixi run sync-tour /绝对路径/gyyz-3d.github.io`，同步校内 23 份 GLB 与预算文件。全景变化时在主页运行 `pixi run poster`，按初始相机与导览光照生成两张 1200 × 800 透明 WebP。用本仓的 `check`、`build`、`verify-assets` 验证。建模工程、游戏增强模型和街区文件均不进入站点。
- **校园图志。** [双语内容清单](../frontend/src/content/guides.ts)控制专题。新增专题时检查语言、图源、地标 ID 和导出测试。模型变更后先构建，进入 Pixi 环境，在 `frontend/` 运行 `deno run -A scripts/capture-guides.mjs`，检查 `src/content/photos/` 的取景，再从根目录重新构建。普通构建生成预览图和二维码卡片，不会重新取景。
- **微信名片。** 将[微信链接](../frontend/scripts/wechat-url.txt)换成新名片解码出的完整公开地址。开发和构建会自动生成二维码，也可运行 `pixi run generate-wechat-qr`。脚本嵌入 [Simple Icons 微信标志](https://simpleicons.org/?q=wechat)并校验 SVG 与 PNG 的扫码结果。再用微信核对联系人，生成的 `frontend/public/contact/` 无需提交。

## 性能评估

| 命令 | 观测内容 |
| --- | --- |
| `pixi run benchmark` | 首页、专题和漫游的请求次数、字节数及页面就绪耗时 |
| `SLOW_GLB=1 pixi run benchmark` | 仅给 GLB 增加 50 ms 和按 10 Mbit/s 换算的整包传输时间 |
| `pixi run benchmark-flights` | 观山湖东西运动区飞行帧间隔及飞行、停稳时的画布分辨率 |

加载评估关闭过渡动画，桌面与模拟手机各用五个新上下文取中位数。杏坛巷往返一中桥和老校门。观山湖从广场经教学区、运动区、模范门到国际部，再回访先前地标检查缓存。`ready` 记录页面就绪，不能代表 GPU 完成显示的时刻。

需要截图时追加输出前缀，如 `pixi run benchmark /tmp/campus`。相对路径以 `frontend/` 为基准。飞行测试开启动画，合并五次采样并报告帧间隔中位数、95 分位数与最大值。对照[观山湖验收](guanshanhu/refinement.md#全校联调)及[资源预算](assets.md#performance-budgets)。
