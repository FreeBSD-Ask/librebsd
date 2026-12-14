---
spec_id: S04
title: Rust 化评估与编程语言标准
task_book: 01-项目管理/01-编纂规划与报告归档/工具链与数据库标准化-任务书-20261127.md
task_book_anchor: 八、Rust 化与编程语言标准（S04 的设计约束）
version: 1.0.2
status: in-progress
goals: [3]
owner: ykla
created: 2026-11-27
updated: 2026-12-03
binding_id: TB-20261127-S04
---

# S04 任务清单：Rust 化评估与编程语言标准

> 状态回填（2026-12-03）：T-S04-001—010 均有仓内证据，标 DONE 并在“状态回填证据”逐条给指针；T-S04-011 无执行证据（四候选经基准全部判“保留”，零改写），保持 TODO。仍有 TODO，frontmatter 状态由 `closed` 改为 `in-progress`。

## 依赖

- S03 的 CLI 契约与并发判据
- S01 的 Rust／供应链标准
- S09 的工具表

## 任务

| ID | 状态 | 任务 | 产出 |
| -- | ---- | ---- | ---- |
| T-S04-001 | DONE | 建候选清单与评分表（121 个 Python 工具）。 | 矩阵骨架 |
| T-S04-002 | DONE | 对候选跑基准（启动、吞吐、内存、I/O）。 | 基准数据 |
| T-S04-003 | DONE | 评估 Rust 生态可行性（DuckDB／Arrow／PDF／OCR／HTTP）。 | 生态报告 |
| T-S04-004 | DONE | 按决策规则给结论（改写／保留／观察）。 | 结论表 |
| T-S04-005 | DONE | 写语言标准（五语言三级）。 | 语言标准 |
| T-S04-006 | DONE | 写 Rust 工程基线与模板。 | 基线＋模板 |
| T-S04-007 | DONE | 写 unsafe 与 FFI／PyO3 规范。 | FFI 规范 |
| T-S04-008 | DONE | 写生产改写方案与回退开关。 | 生产改写方案 |
| T-S04-009 | DONE | 写供应链与 SBOM 方案。 | 供应链方案 |
| T-S04-010 | DONE | 复核：覆盖 121、基准证据、回退可行。 | 复核记录 |
| T-S04-011 | TODO | 经任务审计准入后执行首批生产改写（影子→灰度→回退演练）。 | 首批改写记录 |

## 状态回填证据（2026-12-03）

- T-S04-001：`deliverables/S04/Rust评估矩阵.tsv` 123 数据行（`name`／`lines`／`io_class`／`eco_conflict`／`decision` 等 15 列），覆盖 121 件 Python 工具及新增件。
- T-S04-002：`deliverables/S04/Rust基准实测结果.md`（4 候选启动／吞吐实测）＋矩阵 `benchmark_median_s`／`benchmark_verdict` 列。
- T-S04-003：`deliverables/S04/保留清单.md`“保留理由（逐类）”（PDF/OCR、网络采集、DuckDB 交互、门禁四类生态结论）＋矩阵 `eco_conflict` 列。
- T-S04-004：`deliverables/S04/保留清单.md`（生态绑定 81 件保留；4 件改写候选经基准全部保留）。
- T-S04-005：`deliverables/S04/语言标准.md`（Python／Rust／JavaScript-TypeScript／SQL／Shell 五语言三级）。
- T-S04-006：`00-编纂规则与格式规范/01-规则/脚本与命令/rust/engineering-standards.txt`（工具链与规范性标准单点声明）＋`rust/Cargo.toml`（workspace／profile 模板）＋`.github/workflows/ci.yml` 的 rust-quality 作业（第 196 行起）。
- T-S04-007：`00-编纂规则与格式规范/01-规则/脚本与命令/audit_rust_unsafe.py`（第五十件，U1—U3，含 `--selftest`／`--check`；CI 第 329—333 行）＋`deliverables/S04/生产改写方案.md` §三（`#![forbid(unsafe_code)]`、FFI／PyO3 边界）。
- T-S04-008：`deliverables/S04/生产改写方案.md`（影子运行、灰度、`LIBREBSD_USE_RUST=0` 回退开关）。
- T-S04-009：`00-编纂规则与格式规范/01-规则/脚本与命令/rust/supply-chain/`（`config.toml`／`audits.toml`／`imports.lock`）＋`engineering-standards.txt`（SLSA 1.2／SPDX 3.0.1 条目）＋`ci.yml` SBOM 段（第 262—299 行）。
- T-S04-010：`deliverables/任务书全量复核-20261128.md` §八（矩阵 123 件、4 候选经基准确认、零改写、语言标准与生产改写方案在案）。
- T-S04-011：仍缺——4 候选经基准全部判“保留”，无首批改写对象；“重启改写须另批任务审计准入”的前提尚未触发，故无首批改写记录。

## 完成判据

- 全部任务 DONE，且有证据路径。
- `checklist.md` 全部 PASS，或挂账有批准。
- 变更记入任务书 §19 与 `changelog.duckdb`（如触及入库件）。
- 绑定清单已重算（`BINDING.tsv` 与任务书附录 C）。

## 执行纪律

1. 单批单目标；每批有意图确证、验收判据、回退。
2. 写库另批；写前 guard＋waterlock；写后独立回读。
3. 不删、不移、不改结构；清理另批。
4. 标准引用回官方原文；不凭记忆。
5. 数字给测量命令与时点；不凭记忆报数。
6. 失败即停、复核、再决定；不连续重派。
7. 不设自动化；人在场按批推进。
