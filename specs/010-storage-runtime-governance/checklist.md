# 检查清单：存储与运行时治理（010）

## 规格与登记

- [x] Check 001 010 建议书与 spec 同号配对，`specs/README.md` 有 010 行。
- [x] Check 002 第四十九件 `dbtool audit-spec-pairing --check` PASS（001—010 连续）。
- [x] Check 003 建议书含意图确证六字段、现状实测、决策记录、方案、验收判据、风险、分期。

## Phase A 根清单与门禁

- [x] Check 010 `root-manifest.tsv` 存在、UTF-8 无 BOM、LF，覆盖现况全部根条目。
- [x] Check 011 `git_commit_gate.py --selftest` 42/42 PASS（含新根目录拒与批准放行）。
- [x] Check 012 `dbtool audit-temp-residue --selftest` PASS（含根清单与配额正负例）。
- [x] Check 013 `dbtool audit-temp-residue --scope repo` PASS（根目录无未登记条目）。
- [x] Check 014 `dbtool audit-temp-residue --scope all` PASS（当前 618.7 MiB ≤ 650 MiB）。
- [x] Check 015 `cargo build --release --locked -p dbtool` 成功，二进制已更新。

## Phase A 规则与登记

- [x] Check 020 流程规则 03 根目录新路径节写入根清单与门禁指针。
- [x] Check 021 工程实践规则 §12 写入 `script/` 配额与 TTL 口径。
- [x] Check 022 `gate_registry.rs` 第四十件描述同步新判据。
- [x] Check 023 AGENTS 根目录表与规则调用指针同步（2026-12-21 010 批）。
- [x] Check 024 CI 加入 `dbtool audit-temp-residue --scope repo`。
- [x] Check 025 `changelog.duckdb` 登记本批（id=4448）并跑收口门禁。

## Phase B—D（后续）

- [ ] Check 030 耐久资产回迁与引用修复完成（另批明示）。
- [ ] Check 031 根级历史件迁移清单与引用修复完成（另批明示）。
- [ ] Check 032 `script/` 总量低于 300 MiB 且配额收紧复跑。
- [ ] Check 033 `dbtool doctor` 实现并全绿。
- [ ] Check 034 Python 台账逐件有去留结论且 README 示例统一。
