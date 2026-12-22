# baidu-seo-cli 命令参考

> 本文件只讲 Skill 侧 **CLI 的子命令用法、参数、环境变量与错误码**。
> 服务端接口/协议属于内部实现，Skill 内不展开。
> `<CLI>` 的获取（首次使用按平台从站平 CDN 下载，校验 sha256）见 `SKILL.md`「准备 CLI（首次使用按需下载）」。

## 通用

- 环境变量
  - `ZIYUAN_TOKEN_FILE`：grant_token 本地缓存路径，默认 `~/.baidu-seo-skill/token.json`（0600）。
- 输出：多数子命令输出 JSON；错误按 `errno` + `err_class`：
  - `user`：用户可自行处理，按 `msg` 引导即可，**不需要**展示 logid。
  - `system`：服务内部/未知错误，CLI 会打印 `logid=...`，提示把 logid 反馈百度搜索资源平台。
- grant_token 本地缓存：`exchange` 成功后自动写入缓存；`submit` 不带 `--grant-token` 时自动读取；过期/不存在会提示先 `exchange`；`logout` 清除。

## 子命令

### `version` / `help`
```bash
baidu-seo-cli version      # 打印 CLI 版本
baidu-seo-cli help         # 列出所有子命令
```
- 启动时若服务端要求更高版本，会提示「发现新版本」及下载地址。

### `login-url` —— 生成登录短链
```bash
baidu-seo-cli login-url
```
- 本地生成（无需网络），输出 `{"login_url": ".../webopen/grant?client=..&state=..","state":"..","client_id":".."}`。
- 把 `login_url` 给用户浏览器登录，确权页会展示 32 位**授权码**（一次性、10 分钟）。

### `exchange` —— 授权码换 grant_token
```bash
baidu-seo-cli exchange --code <32位授权码>
```
- 成功后自动写本地缓存（30 天、可撤销）；不展示账号站点信息（AIGC 提报与账号绑定站点无关）。

### `submit` —— 提交上报
```bash
baidu-seo-cli submit --page <page_url> [--site <site_url>] [--title <标题>] \
  [--sitemap-urls-file <文件>] [--grant-token <token>]
```
- 省略 `--grant-token` 时读本地缓存。
- `--site` 可省略（服务端按 page 推导）；`--sitemap-urls-file` 为 `links --out` 产物（每行一条子链）。
- 结果 `status=accepted|rejected`；同天同页幂等（不重复落库、不重复占配额）。

### `check` —— 本地/线上 HTML 的 SEO 诊断
```bash
baidu-seo-cli check --file <html路径> [--json]
```
- 输出 `issues[]`（`rule/severity/desc/fix/impact`）。线上 URL 先抓取页面源码到临时文件再跑。
- 规则与修复方法见 `references/seo-checklist.md`。

### `links` —— 子链回扫
```bash
baidu-seo-cli links --file <html路径> --base <页面线上URL> [--out <文件>] [--json]
```
- 输出同站（`same_site`）/跨站（`cross_site`）清单；`--out` 写同站清单，供 `submit --sitemap-urls-file`。

### `logout` —— 清除本地授权
```bash
baidu-seo-cli logout
```

## 错误码（CLI 输出的 errno）

| errno | 含义 / 处理 |
|---|---|
| -100001 | grant_token 未登录/无效/过期 → 重新走 `login-url → exchange` |
| -100002 | 授权码已使用或已过期（10 分钟）→ 重新确权 |
| -100003 | client 校验失败 → Skill 版本过旧，更新后重试 |
| -100004 | client 校验失败（同上） |
| -100005 | Skill 版本过低 → 按 msg 里的地址下载最新版 |
| -100013 | 触发限流（默认 5 次/60s，按 uid&IP）→ 稍后重试 |
| -100029 | 超日配额（主链 5 条/天、子链 20 条/天，每账号） |
| -100030 | page_url 不属于 site_url |
| -100031 | 归属失败：AIGC 下表示 page 域名不在平台允许名单（反馈资源平台添加）；不要换账号/改普通收录 |
| -100032 | sitemap 子链超限（>500）或含非法/跨站 URL |
| -100033 | 风控/反作弊拦截（自助整改后重试） |
| -100040 / -100041 | 账号被限制使用/被限制提交 → 原样转述 msg（含原因/恢复时间），不要换号绕过 |
| -4030001 | 功能未开放（灰度未开） |
