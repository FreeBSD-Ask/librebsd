# 任务清单：全项目一致性与完备性审计及治理（012）

**Feature**：`specs/012-full-project-consistency-audit/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/012-全项目一致性与完备性审计及治理建议书-20261228.md`

> 本任务清单仅登记任务，不执行。执行另批明示。
> **2026-12-28 ykla 令**：Phase C 剩余任务全部移交 008 线代为执行，已合入 `specs/008-claim-doubt-evidence-base/tasks.md` 的 "代执行任务（来自 011 Phase C）" 节；011 本清单保留作追踪，执行进度以 008 tasks.md 为准。

## Phase A — 止血（高优先级，低风险）

- [ ] T-A01 清理旁路备份副本 `script/_008_g19/008-5-台账.bak`（第四十六件口径：识别→记录→删除→复扫）
- [ ] T-A02 清理根目录残留 3 件：`D:librebsdscript_tmp_ref2539_58.txt`、`_tmp/`、`w2g7_files.txt`（按 cleanup_temp.py --plan → ykla 审 → --apply）
- [ ] T-A03 修复 2 个 in-flight 批记文件的直角引号（`00-008-14-wave2-批记-20261222.md` ×4、`00-008-15-wave2-批记-20261224.md` ×8）——由所属线收口
- [ ] T-A04 修复 26 个 CRLF 工作树文件（git 存储为 LF；用 `fix_md_invisible.py` 或 `dos2unix` 统一 LF，重跑 disk-terminology T2）
- [ ] T-A05 修复 `技术债登记.md` 2 处千分撇 → 千分空（proofread-forms P2）
- [ ] T-A06 修复 memory 门禁直角引号 5 处（`wave2-008-5-alocal-fill-20261224.md`）
- [ ] T-A07 修复 U+00AD 软连字符 6 处、U+FFFD 92 处（按缺字恢复/删除流程）
- [ ] T-A08 更新密钥目录 README 清单（16→13 件）与扫描覆盖范围

## Phase B — 同步（中优先级，文档漂移）

- [ ] T-B01 修正 `AGENTS.md:54` 文件结构表旧值（76/544/3954/165 → 75/539/3918/166）
- [ ] T-B02 重写 `01-项目管理/03-架构与技术文档/` 全层，以 Rust `dbtool` 子命令、`duckdb-version-baseline.txt`（2.0.1/3.15.3）、`doc-metrics`（75/539/3918/19363）、`.github/workflows/` 为真值；修正"无 CI"声明与 load.sql 恢复口径
- [ ] T-B03 修正 `13-软件工程/08-intent-first.md`、`09-reflection-generalization.md`、`10-standards-first.md` 中退役 Python 脚本名
- [ ] T-B04 修正 `README.md` 示例命令（`audit_markdown_lint.py` → `dbtool audit-markdown-lint`）
- [ ] T-B05 同步 specs 006/007/009 状态与版本行（frontmatter 与正文一致）
- [ ] T-B06 同步 008 建议书至 v3.3/FR-035/008-21；009 建议书至 closed
- [ ] T-B07 修正 `specs/README.md` 门禁脚本名（`audit_spec_pairing.py` → `dbtool audit-spec-pairing`）与 007 版本号
- [ ] T-B08 修正 `01-项目管理/01-编纂规划与报告归档/index.md` 长线条数与归档清单计数
- [ ] T-B09 修正 `01-项目管理/02-工程决策与技术债/index.md` 技术债计数（27→38）
- [ ] T-B10 修正 `.github/workflows/ci.yml` 注释版本与 `deploy-zola-pages.yml` rustup 钉定

## Phase C — 收口（低优先级 / 长线）

- [ ] T-C01 号文层断号登记：9 个未登记断号（12/19/56/58/61/76/95/118/156-160）逐件查证，95 号文悬空引用修复
- [ ] T-C02 U+3000 全角空格 620 处/22 文件归并为半角空格（target-catalog.md 523 处优先）
- [ ] T-C03 folderdb unindexed 与 mismatch 修复（review_reports 6249、cross_indexes 1、metadata_interfaces 11）
- [ ] T-C04 keyword-index B1 订正（19365 vs 19363）与 content_sha256 重算
- [ ] T-C05 52 个疑问式标题与 91 个〔存疑〕按小节建制规则收口
- [ ] T-C06 9010 个空骨架回填（与 008 线协同，按卷预算）
- [ ] T-C07 496 个短节题（J1）按卷注册白名单处理
- [ ] T-C08 task-lifecycle L3：`rust-toolchain-llvm-native-20261226` 收口结论订正
- [ ] T-C09 00-008-14/15 批记文件 12 处直角引号由所属线收口

## Phase D — 验收

- [ ] T-D01 重跑全套 69 件门禁，确认 Phase A/B 项全部 PASS
- [ ] T-D02 重跑 `dbtool audit-spec-pairing --check` 确认 011 配对 PASS
- [ ] T-D03 重跑 `dbtool sync-baseline --check` 确认口径零漂移
- [ ] T-D04 更新本建议书 §三 门禁基线为整改后版本（追加修订记录）
