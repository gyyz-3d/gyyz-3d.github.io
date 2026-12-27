# 贵阳一中 · 双校区 3D 导览

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

从南明门走到丫丫湖畔，或过一中桥，回到南明河畔的杏坛巷 1 号。
打开[校园导览](https://gyyz-3d.github.io/)，点击黄点或放大地图进入分区。在观山湖漫游页搜索「翠山八景」，可逐一查看八处景观，复制链接分享当前地标。

| 观山湖校区 · 5 区 65 站 | 杏坛巷老校区 · 4 区 17 站 |
| --- | --- |
| [![中心广场上的校旗、春华秋实与逸群楼](docs/showcase/guanshanhu.webp)](https://gyyz-3d.github.io/tour/#landmark=plaza-flags) | [![站在一中桥上望向老校门和主楼](docs/showcase/xingtan.webp)](https://gyyz-3d.github.io/old/tour/#landmark=bridge-deck) |
| [中文漫游](https://gyyz-3d.github.io/tour/) · [English](https://gyyz-3d.github.io/en/tour/) · [建模依据](docs/guanshanhu/references.md) | [中文漫游](https://gyyz-3d.github.io/old/tour/) · [English](https://gyyz-3d.github.io/en/old/tour/) · [复原依据](docs/xingtan/references.md) |

两个校区均为示意模型，尺度、地形及部分建筑细节为近似值。老校区依据老照片复原约 2005 年的面貌。

## 快速开始

安装 [Pixi](https://pixi.sh/)，在仓库根目录运行以下命令，再打开终端显示的地址。

```sh
pixi install --locked
pixi run setup
pixi run dev
```

仓库自带校内轻量模型与海报，可以独立构建。建模工程由私有仓库 `gyyz-3d/model` 维护，第一人称漫游和校外街景由 [game](https://github.com/gyyz-3d/game) 提供。

## 常用命令

| 任务 | 在仓库根目录执行 |
| --- | --- |
| 类型、静态检查、格式与单元测试 | `pixi run check` |
| 导出静态站点到 `frontend/out/` | `pixi run build` |
| 比对导出后的模型与海报 | `pixi run verify-assets` |
| 更新全景海报 | `pixi run poster` |

### 端到端测试

首次运行前用 `pixi run browser` 安装 Chromium。运行 `pixi run e2e-smoke` 检查六个冒烟场景，或用 `pixi run e2e` 执行全量测试。
详见[测试范围与 CI 触发条件](docs/development.md#端到端测试)。

## 文档导航

- [开发与发布](docs/development.md) · [交互规范](frontend/src/scenes/SPEC.md) · [体验复核](docs/site-review.md)
- [资源映射与预算](docs/assets.md) · [观山湖验收](docs/guanshanhu/refinement.md)
- [站点统计与发布验收](docs/measurement.md) · [技术测量基线](docs/growth-baseline.md)

## 许可与致谢

本项目采用 [MITNC-1.0](LICENSE)。感谢[吴昊俣提供的观山湖校区模型与沙盒游戏](docs/guanshanhu/references.md#吴昊俣的观山湖校区模型与沙盒游戏)。
本站独立生成导览资源，复用原作请先向作者确认授权。
