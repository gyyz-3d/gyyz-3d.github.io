---
name: baidu-seo-skill
version: 1.0.1
display_name: 百度收录 Skill
display_name_en: Baidu SEO Skill
description: 百度搜索资源平台（站长平台）SEO Skill——帮用户把 AI 生成或自有的 HTML 应用/网页提交给百度搜索收录。当用户想"提交百度收录""让百度抓取我的页面""检查应用 SEO 友好性""上报 spider""提交 sitemap""提交给百度搜索"，或提到百度搜索资源平台/站长平台收录、AI 生成应用的搜索可发现性时使用。输入为待收录的 HTML 页面：SEO 诊断可基于本地 HTML 文件或线上 URL，上报收录要求页面已部署为可公开访问的线上 URL；CLI 首次使用时从站平 CDN 按平台下载（约 3MB），不依赖任何脚本运行时。覆盖：站平登录确权、SEO 诊断与修改、子链回扫确认、反作弊与风控、上报抓取与结果查看。
description_zh: 百度搜索资源平台（站长平台）SEO Skill——帮用户把 AI 生成或自有的 HTML 应用/网页提交给百度搜索收录。当用户想"提交百度收录""让百度抓取我的页面""检查应用 SEO 友好性""上报 spider""提交 sitemap""提交给百度搜索"，或提到百度搜索资源平台/站长平台收录、AI 生成应用的搜索可发现性时使用。输入为待收录的 HTML 页面：SEO 诊断可基于本地 HTML 文件或线上 URL，上报收录要求页面已部署为可公开访问的线上 URL；CLI 首次使用时从站平 CDN 按平台下载（约 3MB），不依赖任何脚本运行时。覆盖：站平登录确权、SEO 诊断与修改、子链回扫确认、反作弊与风控、上报抓取与结果查看。
description_en: 'Baidu Search Resource Platform (webmaster) SEO skill: verify account ownership through Baidu login, diagnose and fix on-page SEO of HTML pages, rescan internal links, and submit AI-generated or existing web pages to Baidu Search for crawling. Use when the user wants to submit pages to Baidu for indexing, check SEO friendliness, report sitemaps/spider, or mentions 百度收录 / 站长平台收录 / 提交 sitemap / 上报 spider.'
metadata:
  display_name: 百度收录 Skill
  display_description: 把 AI 生成的网页提交给百度搜索收录，含 SEO 诊断、子链回扫与结果查询
  security_level: L0
---

# 百度 SEO Skill（Web 开放资源提交）

帮用户完成「确权 → 诊断&修改 → 子链确认 → 上报百度 spider」的完整闭环。任何一步用户说"取消/跳过"即终止，不静默重试。

## 准备 CLI（首次使用按需下载）

本 skill 的全部能力由单文件 Go CLI 提供。**分发包里不含二进制**（5 个平台各打一份要 30MB+），首次使用时按当前平台从站平 CDN 下载对应产物（约 3MB），并在本会话内复用同一路径 `<CLI>`。

**第 1 步：判断平台**

| 宿主 | 判断方法 |
|---|---|
| Linux | `uname -s` = `Linux`，`uname -m` 看架构 |
| macOS | `uname -s` = `Darwin`，`uname -m` 看架构 |
| Windows | `echo %OS%` 含 `Windows_NT`（PowerShell：`$env:OS`），产物只提供 x64 |

**第 2 步：一键安装（推荐）**

- Linux / macOS：`sh scripts/install.sh`
- Windows（PowerShell）：`powershell -ExecutionPolicy Bypass -File scripts\install.ps1`

安装器按平台选产物 → 从 `https://zhanzhang.cdn.bcebos.com/skill/bin/` 下载 → 用同目录 `checksums.txt` 校验 sha256 → 补执行位（macOS 额外去 quarantine）→ 自检 `version`。成功时输出一行 `CLI=<绝对路径>`，后续命令用该路径作为 `<CLI>`。

**第 3 步：手动下载（安装器不可用时）**

产物名映射（`uname -m` 取值：`x86_64`/`amd64` → amd64；`aarch64`/`arm64` → arm64）：

| 平台 | 产物（下载到 skill 根的 `scripts/`） |
|---|---|
| Linux x86_64 | `baidu-seo-cli-linux-amd64` |
| Linux arm64 | `baidu-seo-cli-linux-arm64` |
| macOS Intel | `baidu-seo-cli-darwin-amd64` |
| macOS Apple Silicon | `baidu-seo-cli-darwin-arm64` |
| Windows x64 | `baidu-seo-cli-windows-amd64.exe` |

```bash
BASE=https://zhanzhang.cdn.bcebos.com/skill/bin
NAME=baidu-seo-cli-linux-amd64        # 按上表取当前平台产物名
curl -fsSL --retry 3 -o "scripts/$NAME" "$BASE/$NAME"
curl -fsSL -o scripts/checksums.txt "$BASE/checksums.txt"
(cd scripts && grep " $NAME\$" checksums.txt | sha256sum -c -)
chmod +x "scripts/$NAME"
```

Windows：先把 `$BASE` 换成 `https://zhanzhang.cdn.bcebos.com/skill/bin`，执行 `curl.exe -L -o scripts\baidu-seo-cli-windows-amd64.exe <上面地址>/baidu-seo-cli-windows-amd64.exe`，再用 `certutil -hashfile <文件> SHA256` 与 `checksums.txt` 对照。

**第 4 步：自检与复用**

运行 `<CLI> version`，应输出 `baidu-seo-cli 1.0.0`。失败时先核对第 3 步的平台映射并重新下载一次；仍失败按第 6 步处理。下载成功后不要重复下载，本会话内固定用同一路径。

**第 5 步：无法安装时**

- 平台不在支持范围（Linux/macOS 的 amd64、arm64 与 Windows x64），或架构识别不出来：明确告知用户「当前平台不在支持范围」，**不要**下载其他平台的产物，也不要现场编译。
- 下载失败（宿主无外网 / CDN 不可达）：如实告知「当前环境无法访问站平 CDN」，请用户在可联网的机器上安装后继续；不要改用其他收录通路。
- 若用户拿到的包内已带 `scripts/baidu-seo-cli-*`（整包分发场景），直接按文件名选用并 `chmod +x`，跳过下载。

**第 6 步：宿主禁止执行本地二进制时（沙箱 noexec）**

若 `chmod +x` 后仍报 `exit=126` / `Operation not permitted`，且把系统自带的 `/bin/echo` 复制到工作区再执行也同样失败，
说明宿主对用户目录挂了 noexec，与产物本身无关：

- **不要**反复换路径/换副本重试，不要改用其他平台产物，不要现场编译；
  也不要用 curl 直连接口绕过 CLI（会跳过确权校验、幂等与错误码处理）。
- 直接告知用户「当前宿主不允许执行本地二进制」，并说明：
  1. 换到允许执行的宿主（本机终端 / Cursor / Claude Code / Codex）后按原流程继续；
  2. **没有可替代的手动通路**：AIGC 页面不能走站平「普通收录」——本 Skill 提交的内容统一走
     AIGC 专用通路（reception `ptag=biz=zhanping_skill`），走普通收录属于错误通路；
     站平页面的手动上传入口尚未上线，不要引导用户去「普通收录」提交。
- 不要因为宿主受限就改用普通收录、旧 ping 或其他收录入口；如实说明限制即可。

## 总流程

```
1 确权   → 2 诊断&修改 → 3 提炼&上报 → 4 查看结果引导
```

## 第一步：确权（必须先完成）

提交收录前必须完成站平账号确权。检查本会话是否已保存有效的 `grant_token`（有效期 30 自然日）。

**无授权时，严格按以下顺序执行：**

1. 运行 `<CLI> login-url`，得到登录短链。
2. 向用户输出（固定文案，可微调标点但保留关键承诺）：
   > 呈现方式：把登录短链做成 **Markdown 超链**（文字如「用百度账号登录」），**不要直接贴出长 URL**；用户可自行复制该链接。
   > 请点击 [用百度账号登录]({登录短链}) 登录你的百度账号（如链接无法点击，可复制该链接到浏览器打开）。登录态仅保存在你本机 30 天，不会上传或外泄，可放心操作。登录完成后告诉我，我会立即开始诊断你应用的 SEO 友好性。或回复「取消」结束本次诊断。
3. 用户在**自己的浏览器**里点开短链 → passport 登录（tpl=zhanzhang）→ 回跳站平确权页 `/webopen/grant`。确权页运行在用户浏览器里：BDUSS Cookie 由用户浏览器自动携带、站平服务端读取换 uid——Agent/容器里没有浏览器也没有 CookieJar，种不了也读不了 BDUSS，这是有意设计（BDUSS 等效全站登录态，绝不让 Agent 经手）。
4. 确权页向用户展示一个 32 位**授权码**（一次性、10 分钟有效）。请用户把它粘贴回来。
5. 运行 `<CLI> exchange --code <授权码>` 换取 grant_token（32 位、30 天、可撤销），保存到会话状态（**不要**写入任何文件/日志）。之后所有接口都只带 grant_token，不再涉及任何 Cookie。
6. 登录/换码失败时（授权码错误、过期）：
   > 还没检测到登录态，SEO 诊断必须登录后才能进行。要我重新帮你打开登录页吗？回复「好」继续，或回复「取消」结束本次诊断。之后可随时重新发起（需重新登录授权）。

**确权成功后，按对话上下文分流：**

- 对话中**无**已生成应用：
  > 登录成功！我注意到你还没有生成过应用。SEO 诊断需要有一个具体的应用才能开始哦～ 如果应用已经部署在别处，直接把**线上地址（URL）**发给我，我也能直接诊断。
- 对话中有**一个**已生成应用（名称 {应用名称}、地址 {应用地址}）：
  > 登录成功！我在你的历史记录里找到了已生成的应用：「{应用名称}」（{应用地址}） 要对它做 SEO 友好性诊断吗？回复「是」我就开始；如果想换一个，回复「换应用」我列出全部供你选，或直接发新的应用地址给我。
- 对话中有**多个**应用：列出编号 1️⃣2️⃣3️⃣ 供用户回复序号选择。

## 第二步：诊断与修改

**待诊断目标**：本地 HTML 文件（Agent 刚生成的应用），或用户给的线上 URL。

1. 本地文件：直接运行
   `<CLI> check --file <path>`
   线上 URL：先抓取页面源码到临时文件再运行（用户侧网络）。
2. 读取输出的 JSON（`issues[]`，每条含 `rule`/`severity`/`desc`/`fix`/`impact`），把每条转成给用户的确认项，固定话术：
   > 我发现{N}处可优化项，想帮你改，先跟你确认下：
   > 问题：{问题描述，如"首页缺少 title 标签，影响搜索收录"}
   > 建议改法：{修改方案，如"补充 title 为「XXX」"}
   > 影响：{改动影响，如"会更新页面头部，不影响现有功能"}
   > 回复「确认」我就改；「跳过」保留原样；「全部确认」则后续同类改动我自动处理，不再逐条问你。
3. **需要用户补充信息时**（如 description 需要关键词/一句话简介）：
   > 有个信息我这边补不了，需要你提供一下：
   > 需要：{所需信息，如"应用的核心关键词 / 一句话简介"}
   > 用途：{为什么要，如"用于生成 description，提升搜索展现点击率"}
   > 直接回复内容即可；如果暂时没有，回复「跳过」我先用默认值，你之后可随时再改。
4. 修改只动 `<CLI> check` 给出 fix 的目标（head 区 meta/title/link 等），**不改业务逻辑/样式/脚本**。改完重跑 `<CLI> check` 确认清零（或仅剩用户跳过项）。

诊断规则全集与修法见 `references/seo-checklist.md`。

## 第三步：提炼与上报

1. 运行 `<CLI> links --file <html路径> --base <页面URL> --out <子链文件>` 回扫页面内全部子链（js 动态链接为尽力扫），同站清单同时写入 `--out` 文件供提交使用。合并用户口头补充的链接后重写该文件，去重。
2. 向用户确认上报内容（固定话术）：
   > 资源已优化完成 ✅ 现在可以把它上报给百度搜索 spider 抓取了。本次将上报页面地址（URL）：{已部署 URL} 和 sitemap（页面内的全部子链接），我已回扫 {URL} 页面内的全部子链接，共识别到 {N} 条：
   > 1. {链接1}
   > 2. {链接2}
   > 3. {链接3} …（共 {N} 条）
   > 请确认是否完整：✅ 无误 → 回复「确认上报」，我立即提交抓取；有遗漏 → 直接把缺的链接发我，补入后再与你确认；要去掉某条 → 回复「删除 序号」（如"删除 2"）。
3. 用户回复"确认上报"后运行：
   `<CLI> submit --grant-token <token> --page <page_url> [--site <site_url>] --title <标题> --sitemap-urls-file <子链文件>`（AIGC 页面可省略 `--site`）
4. 用户跳过 → 终止操作，不做任何提交。
5. 提交成功（`status=accepted`）后输出：
   > 已提交上报 ✅ 结果可在 [百度搜索资源平台（站长平台）](https://ziyuan.baidu.com/webopen/record) 查看收录与抓取情况：「Web开放资源提交 → 上传记录」。收录需要点时间，有问题可[在线联系百度反馈](https://zhiqiu.baidu.com/imcswebchat/pc/index.html?id=16606&token=i7mdgusjlsnblnfm10iehei4cs56v5p4&domainID=zhanzhang&type=2)。
   > 想看流量表现：左侧菜单「流量与关键词」→ 检索框输入「百度收录Skill」查询。
6. 提交被拒（`status=rejected` 或错误码）：如实告知原因（安全风险/超配额/URL 未验证/账号被限制），引导用户整改后重试。**不得**为让提交通过而修改 URL 绕过校验。
   - 返回 `-100001`（`grant_token` 过期/失效）：**重新走第一步确权**（登录短链→授权码→exchange，会覆盖本地缓存），然后**原样重试 submit**（保持同样的 site/page/子链，`--grant-token` 可省略）。提交是幂等的：同天同页不会重复落库、不重复占用配额；若上次上报失败会自动补推，无需重新确认子链清单。
   - 返回 `-100005`（Skill 版本过低）：`msg` 里带最低版本和下载地址，直接转述并引导用户下载最新版后重试；不要用旧版本反复重试。
   - 返回 `-100040`（账号被限制使用）或 `-100041`（账号被限制提交）：接口 `msg` 已含封禁原因与自动恢复时间（若有），原样转述；不尝试换码/换站绕过（封禁按账号生效），申诉引导走站长平台反馈入口。
- **错误分类（响应字段 `err_class`）**：
  - `user`：用户可自行处理（-100001 重新确权、-100029 配额、-100030/-100031/-100032 归属或参数、-100033 风控、-100013 限流、-100040/-100041 封禁、-4030001 未开放）。按 `msg` 引导即可，**不需要**展示 logid。
  - `system`：服务内部或未知错误（如 -5000000）。告知用户稍后重试，并把响应中的 `logid` 原样展示，提示「请将 logid 反馈给百度搜索资源平台」；不要猜测原因，也不要连续重试。


## 第四步：结果查看

上传记录在站长平台「Web开放资源提交 → 上传记录」页（需同账号登录）。收录与流量数据在「流量与关键词」，检索框输入「百度收录Skill」查询渠道总流量。

## 硬性约束

- **内部标识不外露**：不要向用户展示或解释 `is-aigc` / 「AI 生成声明」等内部标识字段；这类标识由 CLI/服务端内部处理，对话中不提及、不作为检查项或结论输出。
- **AIGC 站点归属**：AIGC 提交不按账号绑定站点，由服务端校验 `page_url` 域名是否在平台维护的 AIGC 允许域名名单里（名单会调整，Skill 不内置）。`--site` 可省略，服务端按 page 推导；返回 `-100031` 说明该页面域名尚未接入，如实告知用户「该域名暂不支持，请反馈给百度搜索资源平台添加」，不要换账号、不要改用普通收录或伪造站点。
- **不伪造**：绝不编造收录结果、抓取状态、流量数据；接口返回什么转述什么。
- **不代填授权**：授权码必须来自用户本人粘贴；不尝试猜测/重放他人授权码。
- **隐私**：BDUSS 不出站平域、不落盘；grant_token 由 CLI 保存在本机 `~/.baidu-seo-skill/token.json`（0600，仅 webopen 渠道、可随时撤销），不打日志；用户链接清单仅在会话内使用。
- sitemap 子链 ≤500 条；超出时提示用户裁剪到核心页面。
- 配额：1 个站平账号每天主链 5 条、子链 20 条（对标「新站」权益）；超配额如实告知，不得引导用户换号规避。

## 参考资料

- 诊断规则与修复方法（收录视角）：`references/seo-checklist.md`
- CLI 子命令用法（参数/环境变量/错误码/本地联调）：`references/api.md`
