---
spec_id: "010"
title: 存储与运行时治理（根目录清单、script 配额与工具链收口）
recommendation: 01-项目管理/01-编纂规划与报告归档/010-存储与运行时治理建议书-20261221.md
task_book: 01-项目管理/01-编纂规划与报告归档/010-存储与运行时治理建议书-20261221.md
version: 1.0.0
status: in-progress
owner: ykla
created: 2026-12-21
updated: 2026-12-21
revision: 2026-12-21 v1.0 立项并完成 Phase A 止血（根清单、script 配额、B2 根目录拦截、第四十件扩展、规则与登记同步）
goals: [1, 2, 3, 4, 5, 6, 7]
---

# 规格：存储与运行时治理（010）

**Feature**：`specs/010-storage-runtime-governance/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/010-存储与运行时治理建议书-20261221.md`
**创建**：2026-12-21
**状态**：in-progress（Phase A 已完成；Phase B—D 待活跃会话收口与另批明示）
**批准**：ykla 2026-12-21 四答——保留 `script/` 但加配额；存量由其他会话处理；新建 010 建议书＋spec；先止血、稍后迁移。

## 0. 意图确证（档 A 摘要）

- **用户原话（逐字）**：“让目录结构、文件存储结构标准化规范化，不要再生成大量不可追溯的垃圾临时缓存文件，尤其禁止在根目录下生成文件或文件夹（除非显式批准）。让工具链和程序标准化规范化。有问题问我，有建议提出，给出不计成本的最佳解决方案给我。”
- **任务方向与目标**：以单一机读根清单与 `script/` 配额把根目录与临时区纳入机器可判的治理；先止血不动物理存量，再分期收口工具链与历史根件。
- **范围**：根目录物理条目、`script/` 配额与生命周期、`git_commit_gate.py` B2、`dbtool audit-temp-residue`、`specs/010` 四件套、相关规则与 CI 登记。
- **范围外**：书稿正文、数据库写入、`05-卷册大纲/`、`12-数据库备份/` 内容、存量文件删除与迁移（Phase B／D 另批）。
- **非目标**：不重排编号目录；不新建根目录；不设自动化；不追溯改写既有 001—009。
- **验收判据**：建议书 §五 A-01—D-01；本 spec FR-001—FR-012；`checklist.md` Check 001—030。
- **手段自由度**：既有 Rust `dbtool` crate、既有 `git_commit_gate.py`、TSV／TXT 清单、既有门禁与回归；不新增依赖。
- **未知／[待验证]**：其他活跃会话对 `script/` 的写入峰值；根级历史件迁移落点；Phase C Python 台账逐件去留。

## 1. 范围

### 1.1 范围内

- `root-manifest.tsv` 与 `script-quota.txt` 两个机读清单。
- `git_commit_gate.py` B2 判据与 selftest。
- `dbtool audit-temp-residue` 根清单与配额判据、selftest、release 重建。
- `specs/README.md` 010 行与 010 四件套。
- 流程规则 03、工程实践规则 §12、`gate_registry.rs` 第四十件描述的同步。
- CI 接线（Phase C 任务）。

### 1.2 范围外

- 存量 `script/` 与根目录隐藏工具目录的删除、迁移、隔离（由其他会话处置或 Phase B 另批）。
- 根级历史件 `mckusick.html`、`favicon.ico`、`logo.svg` 的迁移与引用修复（Phase B）。
- `dbtool doctor` 实现与 Python 逐件退役（Phase C）。

### 1.3 非目标

- 不改动 `05-卷册大纲/` 任何内容。
- 不删除 `12-数据库备份/` 任何条目。
- 不把 `.trae/specs/` 入库。

## 2. 用户故事与验收场景

### US-1 根目录不可私自新增（P0）

作为项目所有者，我需要任何新根文件或新根目录（含其中文件）在提交口被拒，在本地常备门禁报错。

- AC-1：`git_commit_gate.py --selftest` 含“新根目录拒／批准放行”正负例，42/42 PASS。
- AC-2：`dbtool audit-temp-residue --scope repo` 在当前树 PASS；注入未登记根条目时 FAIL。

### US-2 `script/` 有配额与生命周期（P0）

作为维护者，我需要 `script/` 总量有单源上限，超限即 FAIL，新产物按会话目录约定与 TTL 可清理。

- AC-1：`script-quota.txt` 声明过渡上限 650 MiB、目标 300 MiB、TTL。
- AC-2：`dbtool audit-temp-residue --scope all` 超限夹具命中，当前树 PASS。

### US-3 治理载体可查可配对（P0）

作为接手人，我能在 `specs/README.md` 看到 010 行并与建议书双向可达。

- AC-1：第四十九件 `--check` PASS，001—010 连续。
- AC-2：建议书头部“配对规格”与 `spec.md` frontmatter `recommendation` 互指。

### US-4 工具链单一入口（P1，Phase C）

作为审计者，我能用 `dbtool doctor` 检查运行时版本与门禁状态，README 示例不再指向退役 Python 入口。

- AC-1：`dbtool doctor` 全绿。
- AC-2：Python 台账逐件有去留结论且豁免有登记。

## 3. 功能需求

- **FR-001**：`00-编纂规则与格式规范/01-规则/脚本与命令/root-manifest.tsv` 为根目录允许条目的唯一机读清单，列 `entry`／`type`／`status`／`owner`／`purpose`／`lifecycle`／`retention`；`status=tracked` 必需，`ignored`／`runtime`／`temp` 可选。
- **FR-002**：`git_commit_gate.py` B2 以新增路径首段查根清单，拦截根级文件与新根目录内任意文件；`APPROVED-BY-OWNER:` 放行。
- **FR-003**：`dbtool audit-temp-residue` 核对物理根目录与根清单：未登记条目 FAIL，必需项缺失 FAIL，可选运行态缺失不误报；缺清单 FAIL。
- **FR-004**：`00-编纂规则与格式规范/01-规则/脚本与命令/script-quota.txt` 声明 `total_mb`／`target_mb`／`session_ttl_hours`／`cache_ttl_days`／`quarantine_ttl_days`；`--scope all` 递归统计 `script/` 超限即 FAIL。
- **FR-005**：`script/` 保持唯一合法临时区地位；新会话临时产物置 `script/_session/<YYYYMMDD-HHMMSS>-<id>/`，会话收口 24 小时内自清；Phase B 不改变根级目录清单。
- **FR-006**：`specs/010-storage-runtime-governance/` 四件套齐备且非空；`specs/README.md` 有 010 行且状态与 frontmatter 一致。
- **FR-007**：建议书与 spec 双向配对（建议书含 `specs/010-storage-runtime-governance/`，frontmatter `recommendation` 指回建议书）。
- **FR-008**：`gate_registry.rs` 第四十件描述同步新增判据；`dbtool audit-gate-registry` 通过。
- **FR-009**：流程规则 03 根目录新路径节与工程实践规则 §12 写入根清单／配额指针；AGENTS 根目录表登记 010 决定（Phase A 最小同步）。
- **FR-010**：Phase C 新增 `dbtool doctor`，一次检查 dbtool、Python、DuckDB、bun／Node、Git hooks、根清单与配额；全绿方算工具链达标。
- **FR-011**：Phase C 对 `脚本与命令/` 全部 `.py` 建立逐件台账（保留豁免／迁 Rust／归档删除），README 示例以 `dbtool` 为准。
- **FR-012**：CI 运行 `dbtool audit-temp-residue --scope repo`（Phase C 接线）；Phase A 门禁 selftest 全通过。

## 4. 非功能需求

- **NFR-001 可复现**：`cargo build --release --locked -p dbtool`；清单为 UTF-8 无 BOM、LF、TSV。
- **NFR-002 只读安全**：门禁不写库、不删文件、不新建根目录；新增判据对现树零改动即 PASS。
- **NFR-003 性能**：`audit-temp-residue --scope repo` 在现树 <2 秒；`--scope all` 不遍历 `.git`。
- **NFR-004 可回退**：本批仅改动清单、门禁脚本／Rust 源、spec 与登记面；回退按 Git。
- **NFR-005 无自动化**：不创建定时／循环任务。

## 5. 验收矩阵

| FR | 验收方式 |
| ---- | ---- |
| FR-001—FR-003 | `git_commit_gate.py --selftest`、`dbtool audit-temp-residue --selftest`/`--scope repo` |
| FR-004—FR-005 | `dbtool audit-temp-residue --scope all`、配额文件复核 |
| FR-006—FR-007 | `dbtool audit-spec-pairing --check` |
| FR-008—FR-009 | `dbtool audit-gate-registry`、规则与 AGENTS 复核 |
| FR-010—FR-012 | Phase C 任务与检查清单 |
