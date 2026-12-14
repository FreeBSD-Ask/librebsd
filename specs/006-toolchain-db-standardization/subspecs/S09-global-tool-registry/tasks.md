---
spec_id: S09
title: 全局工具表
task_book: 01-项目管理/01-编纂规划与报告归档/工具链与数据库标准化-任务书-20261127.md
task_book_anchor: 十一、全局工具表（S09 的设计约束）
version: 1.0.1
status: closed
goals: [8]
owner: ykla
created: 2026-11-27
updated: 2026-12-03
binding_id: TB-20261127-S09
---

# S09 任务清单：全局工具表

> 状态回填（2026-12-03）：T-S09-001—008 均有仓内证据，标 DONE 并在“状态回填证据”逐条给指针；8/8 有据，frontmatter 保持 `closed`。

## 依赖

- S03 的工具分类
- S11 的清理机制
- D 路清点

## 任务

| ID | 状态 | 任务 | 产出 |
| -- | ---- | ---- | ---- |
| T-S09-001 | DONE | 定 schema 与字段来源。 | schema |
| T-S09-002 | DONE | 写四源合并规则。 | 合并规则 |
| T-S09-003 | DONE | 实现生成器。 | 生成器 |
| T-S09-004 | DONE | 实现校验器与 selftest。 | 校验器 |
| T-S09-005 | DONE | 跑全量生成，复核 stable／one-shot。 | 工具表 v0 |
| T-S09-006 | DONE | 建例外覆盖机制。 | 覆盖文件 |
| T-S09-007 | DONE | 写 dashboard 摘要。 | 摘要 |
| T-S09-008 | DONE | 复核：字段、覆盖、tracked 一致。 | 复核记录 |

## 状态回填证据（2026-12-03）

- T-S09-001：`contracts/tool-registry.schema.json`＋`deliverables/S09/工具总表.tsv` 表头 21 字段（与 `audit_tool_registry.py` B1 的 `HEADER` 全等）。
- T-S09-002：`deliverables/S09/工具总表.md`“四源交叉核对”（`git ls-files`／规则 grep／`audit_gate_registry.py`／`folder_db_registry.csv`）＋`build_tool_registry.py` 头部“四源合并”说明。
- T-S09-003：`00-编纂规则与格式规范/01-规则/脚本与命令/build_tool_registry.py`（主表＋one-shot＋dashboard 再生，含 `--check`）。
- T-S09-004：`00-编纂规则与格式规范/01-规则/脚本与命令/audit_tool_registry.py`（第四十八件，B1—B11，含 `--selftest` 六变异＋干净样本）。
- T-S09-005：`deliverables/S09/工具总表.tsv` 120 数据行（不含表头，2026-12-03 17:36 再生日实测）、`one-shot清单.tsv` 43 件；`工具总表.md` 生命周期计数 stable 54／experimental 64／deprecated 2／one-shot 0／external 0。
- T-S09-006：`deliverables/S09/例外覆盖.tsv`（`tool_id`／`path`／`field`／`value`／`reason`）＋`生命周期规则.md` §三“例外覆盖”（允许／禁止覆盖字段）。
- T-S09-007：`deliverables/S09/工具总表.md`（`build_tool_registry.py` 的 `dashboard()` 生成；按生命周期、语言、类别、tracked 计数，`audit_tool_registry.py` B10 复算一致）。
- T-S09-008：`audit_tool_registry.py --check`（B1—B11，含 B6 stable 三判据、B10 dashboard 计数、B11 两 TSV 直角引号 0 处）＋`deliverables/任务书全量复核-20261128.md` §十一（生成器＋校验器＋生命周期规则＋例外覆盖在案）。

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
