---
spec_id: "011"
title: Zola 部署链审计门禁、主题钉定与缓存治理
recommendation: 01-项目管理/01-编纂规划与报告归档/011-Zola部署链与审计门禁加固建议书-20261230.md
task_book: 01-项目管理/01-编纂规划与报告归档/011-Zola部署链与审计门禁加固建议书-20261230.md
version: 1.0.0
status: approved
owner: ykla
created: 2026-12-30
updated: 2026-12-30
revision: 2026-12-30 v1.0 立项并随批次 012 实施
goals: [1, 2, 3, 4, 5]
---

# 规格：Zola 部署链审计门禁、主题钉定与缓存治理（011）

## 0. 意图确证（档 A 摘要）

- **用户原话**：见建议书 §用户原话（全面审计 librebsd 等；实施后构建、回归、提交推送并验证 Pages；不明确处逐个提问）。
- **目标**：修复 librebsd Zola 部署链在 2026-12-30 审计中的全部 P2/P3 项。
- **非目标**：不改书稿叙事与考据、不写数据库、不触碰其他会话状态、不引入新构建依赖。
- **验收**：FR-001—FR-008 与 checklist Check 001—012。

## 1. 功能需求

- **FR-001** `build_zola` 为章索引写 `edit_path = 05-卷册大纲/SUMMARY.md`、为首页写 `edit_path = 05-卷册大纲/目录/zola/site.json`；卷页与 19,363 小节页保持既有真实路径。
- **FR-002** `site.json`：`feed_filenames = ["rss.xml", "atom.xml"]`，`feed_url = ""`。
- **FR-003** 部署工作流钉定主题 `64dd6f6385d92c4f887203fee27f8e4cb74403a0`（v1.2.0），禁止回选 v1.1.0。
- **FR-004** 部署工作流：`zola check --skip-external-links` 前置；构建后阻断 `zola-sep-audit public --config zola.toml`（从 v1.2.0 Release 资产安装，缺即失败）。
- **FR-005** `build` 作业权限仅 `contents: read`；`deploy` 保留 `pages: write` 与 `id-token: write`。
- **FR-006** 体积警戒按 1e9 字节阈值输出精确余量与百分比；实测 970,167,114 字节时给出约 2.98% 余量告警。
- **FR-007** `dbtool cache`：`clean --profile coverage` 清理 `llvm-cov-target`（`all` 包含之）；`exe_sizes` 兼容 Unix 无后缀；`gc` 默认不清理 `rust/target/release` 并纳入 `llvm-cov-target`。
- **FR-008** 37 个书稿源文修复（块引标题转义、shell 提示符行转义、4 跳级标题、4 坏链），保持文字逐字不变。

## 2. 非功能需求

- 文档与代码一致：`05-卷册大纲/目录/zola/README.md` 的 pin、体积、校验与升级说明同步更新；ADR-0030 过时段落由 ADR-0035 修订。
- 可复核：`cargo test --locked -p dbtool` 与本地构建通过；Pages 运行 success 且线上审计零 FAIL。
