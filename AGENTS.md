# 仓库开发规范

## 项目结构

- `frontend/app/` 存放 Next.js 路由和样式。中文漫游页 `/tour/` 与英文漫游页 `/en/tour/` 的功能需保持一致。
- `frontend/src/ui/` 存放 React 组件。在 `frontend/src/scenes/` 中，观山湖和杏坛巷的地标与镜头分别由 `guiyang-campus.ts` 和 `old-campus.ts` 定义，附近目的地由 `campus-navigation.ts` 管理。
- `3d-render/` 生成 `frontend/public/campus-preview/` 中的模型。通过[建模指南](3d-render/README.md)定位建筑模块，通过[资源映射](docs/assets.md)查找对应的近景文件。观山湖和杏坛巷的建模代码分别位于 `guanshanhu/` 和 `xingtan/`，观山湖有十七个近景文件，杏坛巷有四个。

## 本地开发

尽量在根目录用 Pixi 统一管理开发指令。用 `depends-on` 复用前置任务，仅供内部调用的任务以 `_` 开头。

在仓库根目录依次执行 `pixi install --locked` 和 `pixi run setup`，按锁文件安装环境和前端依赖。

| 命令 | 用途 |
| --- | --- |
| `pixi run dev` | 启动本地开发服务器 |
| `pixi run check` | 通过 Deno 执行 TypeScript 严格类型检查、Deno lint、ESLint、格式检查和单元测试 |
| `pixi run fmt` | 用 Deno 格式化前端文件 |
| `pixi run build` | 导出静态站点到 `frontend/out/` |
| `pixi run browser` | 在首次运行端到端测试、性能评估或生成海报前安装 Chromium |
| `pixi run e2e-smoke` | 构建静态站点并执行 [6 个冒烟场景](README.md#端到端测试) |
| `pixi run e2e` | 构建静态站点并执行全量 Playwright 测试和独立统计检查 |
| `pixi run benchmark` | 构建静态站点并评估桌面和模拟手机的模型加载性能 |
| `pixi run benchmark-flights` | 采集观山湖运动区镜头过渡的动画帧间隔 |
| `pixi run verify-assets` | 对比最新导出与仓库中的二十五份校园资源 |

修改模型几何后执行 `pixi run render`。全景发生变化时用 `pixi run poster` 更新海报。生成器和对应资源一并提交。

## 代码与测试

TypeScript 使用两空格缩进、双引号和分号。组件用 PascalCase，函数用 camelCase，文件名用 kebab-case，如 `site-header.tsx`。Python 使用四空格缩进和 snake_case。修改 Next.js 代码前阅读[前端说明](frontend/AGENTS.md)。

Deno 单元测试放在 `frontend/tests/*.test.js`，通过 `pixi run test` 执行，覆盖受影响的路由、镜头过渡和资源预算。交互测试写入 `frontend/tests/e2e.mjs`，确保首页不请求模型，选择地标后才下载近景。

## 文档与截图

- README 简述项目与快速开始。技术细节放在 `docs/` 或模块说明中，同一内容只维护一份。
- 就地更新当前用法、依据和限制。改动由 Git 记录，背景、对照与验证结果写入 PR 正文。
- 仅根目录 README 的项目展示截图可入库，每个校区一张压缩 WebP。评审、验收和改动对照截图不得提交到 Git。

## 提交信息

手写提交、压缩合并提交和 PR 标题遵循[约定式提交](https://www.conventionalcommits.org/zh-hans/v1.0.0/)，统一使用 `type(scope): 中文摘要`。

- 类型和作用域保留小写英文。类型可选 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`build`、`ci`、`chore`、`revert`。
- 作用域简短明确，如 `frontend`、`tour`、`viewer`、`models`、`e2e`、`actions`、`pages`。全仓库变更可省略作用域。
- 使用半角冒号和一个空格。摘要用中文动词开头，完整标题不超过 72 个字符，末尾不加句号。专有名词、路径和代码标识保留原文。
- 每次提交聚焦一个主题。需要补充背景时，空一行后用中文说明原因和影响。破坏性变更在冒号前加 `!`，并用 `BREAKING CHANGE:` 标记中文迁移说明。

示例

- `feat(frontend): 新增校园漫游独立页面`
- `fix(viewer): 修正南明门镜头位置`
- `perf(models): 减小校园全景模型体积`
- `docs: 更新本地开发说明`

## 问题反馈与合并请求

Issue 和 PR 模板的名称、字段、章节标题、示例和填写提示使用中英双语，中文在前。Issue 标题和正文使用中文，按[问题模板](.github/ISSUE_TEMPLATE/)选择程序故障、模型勘误或功能建议。勘误需写明观察位置和方向，区分实地观察与推测。

PR 标题遵循提交信息规范，概括相对目标分支的全部变更。创建或更新 PR 时，包括通过命令行或接口操作，都使用[合并请求模板](.github/pull_request_template.md)。正文使用中文，保留模板的双语分节标题，提交前移除提示注释。

- **变更说明 / Summary** 写明动机、方案和影响，涉及破坏性变更时补充迁移步骤。
- **验证结果 / Verification** 列出实际执行的检查、结果及未验证项。
- **界面截图 / Screenshots** 界面变更须在创建或编辑 PR 时，将桌面端和移动端各一组「改动前 / 改动后」截图直接上传并嵌入正文。同端前后保持页面、视角、窗口尺寸与操作状态一致。其他变更可省略本节。
- **关联问题 / Related Issues** 引用相关问题编号，如 `#123`。需要自动关闭问题时使用 `Closes #123`，没有关联时填“无”。

提交、更新或重新打开 PR 时按目标分支选择 E2E 模式。目标为 `dev` 时跑冒烟，目标为 `main` 时跑全量。推送到 `main` 跑全量，推送到 `dev` 不触发 CI。手动运行时仅 `main` 跑全量，其他分支跑冒烟。仅在 `main` 上推送或手动运行且检查通过后部署 GitHub Pages。遵守 `main` 的分支保护和签名要求。
