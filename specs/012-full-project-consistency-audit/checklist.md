# 验收检查清单：全项目一致性与完备性审计及治理（012）

**Feature**：`specs/012-full-project-consistency-audit/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/011-全项目一致性与完备性审计及治理建议书-20261228.md`

## Check 001—010：治理载体

- [ ] Check 001 `specs/012-full-project-consistency-audit/` 四件套齐备且非空
- [ ] Check 002 `specs/README.md` 有 012 行，编号 001—012 连续
- [ ] Check 003 `spec.md` frontmatter `recommendation` 指向建议书路径且文件存在
- [ ] Check 004 建议书头部“配对规格”指回 `specs/012-full-project-consistency-audit/`
- [ ] Check 005 `dbtool audit-spec-pairing --check` PASS
- [ ] Check 006 建议书含意图确证（档 A）六字段
- [ ] Check 007 建议书 §三 门禁基线与 `script/_audit011/` 日志对照一致
- [ ] Check 008 建议书 §四 口径四方对照表含 doc-metrics/AGENTS 口径块/AGENTS 文件结构表/92 号文/卷册树实测
- [ ] Check 009 建议书 §五 发现清单每条含 `文件:行号 → 问题类型 → 简述 → 严重度`
- [ ] Check 010 建议书 §六 分阶段整改方案含 Phase A/B/C 与批次号

## Check 011—020：门禁基线（Phase A 完成后）

- [ ] Check 011 `dbtool md-quote-glyphs` PASS（2 文件 12 处清零）
- [ ] Check 012 `dbtool md-bold-spacing --all` PASS（01-规则/README.md、ROW_MINE块体格式规则.md）
- [ ] Check 013 `dbtool scan-invisible` 无 U+3000/U+00AD 新增；U+FFFD 按缺字恢复/删除流程披露
- [ ] Check 014 `dbtool audit-disk-terminology` PASS（T1 33 处、T2 26 文件 CRLF 清零）
- [ ] Check 015 `dbtool audit-proofread-forms` PASS（技术债登记.md 2 处）
- [ ] Check 016 `dbtool audit-sidecar-backup` PASS（.bak 清零）
- [ ] Check 017 `dbtool audit-temp-residue --scope repo` PASS（3 件根目录残留清零）
- [ ] Check 018 `dbtool audit-memory` PASS（直角引号 5 处清零）
- [ ] Check 019 `dbtool audit-task-lifecycle` PASS（L3 rust-toolchain 收口）
- [ ] Check 020 `dbtool audit-keyword-index` PASS（B1 订正）

## Check 021—030：同步与收口（Phase B/C 完成后）

- [ ] Check 021 `AGENTS.md:54` 文件结构表与口径块一致（75/539/3918/166）
- [ ] Check 022 `01-项目管理/03-架构与技术文档/` 无退役 Python 脚本名作为现行入口
- [ ] Check 023 `13-软件工程/` 无退役 Python 脚本名
- [ ] Check 024 `README.md` 示例命令全部为 `dbtool` 子命令
- [ ] Check 025 specs 006/007/009 frontmatter 与正文状态一致
- [ ] Check 026 008/009 建议书版本与 spec 同步
- [ ] Check 027 `specs/README.md` 门禁脚本名为 `dbtool audit-spec-pairing`
- [ ] Check 028 号文层 9 个未登记断号全部有登记或修复
- [ ] Check 029 folderdb unindexed 与 mismatch 清零
- [ ] Check 030 `dbtool sync-baseline --check` PASS（口径零漂移）
