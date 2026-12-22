# SEO 诊断规则全集（`baidu-seo-cli check` 依据）

对齐 spider 侧《HTML搜索发现与收录 Skill-spider侧依赖字段搜集》与《自有产品推送通路说明》网站优化要求。每条规则输出：
`{"rule": "<id>", "severity": "P0|P1|P2", "desc": "<问题>", "fix": "<改法>", "impact": "<影响>"}`

## P0（影响收录，必须修）

### title
- `<head><title>` 存在、非空、去空白后 ≤32 个汉字长度（64 字节）。
- 与页面主旨一致：不得是"Untitled""未命名""index"或纯文件名。
- 多页面应用：各页面 title 不得完全相同。
- fix：用页面核心功能名生成（需要用户提供关键词时先问）。
- impact：仅更新 `<head>`，不影响功能。

### description
- `<meta name="description">` 存在、非空、≤200 字。
- 内容体现页面主旨，避免与 title 完全重复。
- fix：基于 title + 用户提供的"一句话简介"生成。
- impact：仅更新 `<head>`。

### dateUpdate（发布/更新时间）
- `<meta name="dateUpdate" content="YYYY-MM-DD[ HH:MM:SS]">` 存在且格式合法（也接受 ISO8601）。
- fix：补当前日期。用于搜索排序与展现的时间信号。
- impact：仅新增 meta。

### iframe 禁忌
- **正文不得嵌套 iframe**（搜索引擎大多不索引 iframe 内文本，会导致摘要为空）。
  - 判定：iframe 占视口主体（宽高 > 60% 或 style 有 100%）视为正文嵌套；装饰性小 iframe（广告位、评论挂件）放行并提示。
- fix：把 iframe 内容物化为同页 DOM（需用户确认改动较大）；或至少在 iframe 外补一段等价文本内容（`<noscript>` 不算）。
- impact：DOM 结构变化，需要回归功能。

### robots / noindex
- `<meta name="robots" content="...noindex...">` 或 `none` → 移除 noindex/none。
- fix：改为 `index,follow` 或删除该 meta。
- impact：仅更新 meta。

## P1（影响质量分与展现）

### canonical
- `<link rel="canonical" href="...">` 存在且指向本页规范 URL（无冗余参数、全小写）。
- fix：补 canonical 指向当前规范地址。

### URL 规范（对线上 URL）
- 纯净：无无效追踪参数（utm_* 除外场景按业务定，原则能删则删）。
- 全小写：路径部分无大写字母；同目录不得出现仅大小写不同的双路径。
- fix：服务端 301 或统一链接引用；Skill 侧只提示，不自动改线上路由。

### 结构化数据（JSON-LD）
- 期望类型：`WebApplication` / `SoftwareApplication`（工具类应用）、`WebPage`（兜底）。
- 必填字段：`name`、`url`；推荐 `description`、`applicationCategory`、`operatingSystem`、`datePublished`/`dateModified`。
- fix：在 `</head>` 前注入一段 JSON-LD（用户确认后）。
- impact：新增 script type="application/ld+json"。

### viewport / 移动适配
- `<meta name="viewport" content="width=device-width, initial-scale=1">` 存在。
- fix：补充标准 viewport。

### sitemap 可发现性
- 应用若有多个页面，建议根路径提供 `sitemap.xml` 并在 robots.txt 声明；Skill 上报走显式子链清单，不依赖此文件（但建议补齐）。

## P2（建议项）

- `<html lang>` 声明；charset 声明（`<meta charset="utf-8">`）在前 1024 字节内。
- 图片有 alt；外链 rel 属性合理。
- 页面首屏含真实内容文本（非纯 JS 渲染空壳）——spider 回扫对 js 类内容扫不全，重要子链请以 `<a href>` 落地。

## 输出格式（`<CLI> check --file <html> --json`）

```json
{
  "file": "...",
  "title": "...",
  "issues": [
    {"rule": "title.missing", "severity": "P0", "desc": "缺少 title 标签，影响搜索收录",
     "fix": "补充 title 为「XXX」", "impact": "会更新页面头部，不影响现有功能"}
  ],
  "summary": {"P0": 2, "P1": 1, "P2": 0}
}
```
