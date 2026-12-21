# 任务：存储与运行时治理（010）

## Phase A 止血（本批）

- [x] **T001** 建 `specs/010-storage-runtime-governance/` 四件套与 010 建议书，补 `specs/README.md` 行，跑第四十九件。
- [x] **T002** 建 `root-manifest.tsv`，覆盖现况全部根条目（必需 vs 可选运行态），与物理树双向核对。
- [x] **T003** 升级 `git_commit_gate.py` B2：按根清单首段拦截根级文件与新根目录内任意路径；selftest 42/42 PASS。
- [x] **T004** 扩展 `dbtool audit-temp-residue`：`check_root_manifest`＋`check_script_quota`；selftest 正负例通过；`--scope repo`／`--scope all` PASS。
- [x] **T005** 建 `script-quota.txt`：过渡 650 MiB／目标 300 MiB／TTL 24h·7d·30d。
- [x] **T006** 规则同步：流程规则 03 根目录节、工程实践规则 §12、`gate_registry.rs` 第四十件、AGENTS 根表与规则调用指针。
- [x] **T007** CI 接线：`.github/workflows/ci.yml` 文本与格式层增 `dbtool audit-temp-residue --scope repo`。
- [x] **T008** 收口留痕：`changelog.duckdb` 登记本批（id=4448），门禁全跑。

## Phase B 归位（待活跃会话收口，另批明示）

- [ ] **T011** 耐久资产回迁：`script/_font_embed_20260905` 字体源 tgz 迁入正典资产目录并改 `font_subset_rebuild.py` 路径。
- [ ] **T012** 根级历史件迁移：`mckusick.html` 迁 `03-原始史料库/`；`favicon.ico`／`logo.svg` 按引用面定案；影响面扫描＋引用修复。
- [ ] **T013** 存量处置由其他会话按 cleanup 流程执行；本线只复核清单与 `script/` 总量。
- [ ] **T014** `script/` 内会话目录约定与 TTL 落地复核（新产物是否仅在 `script/_session/`）。

## Phase C 工具链收口

- [ ] **T021** 实现 `dbtool doctor`：版本、依赖、Git hooks、根清单、配额一次体检。
- [ ] **T022** `脚本与命令/` 115 个 `.py` 逐件台账（留／迁 Rust／归档删除），豁免登记有据。
- [ ] **T023** README 运维示例统一 `dbtool`；依赖版本单一基线。
- [ ] **T024** CI 接线与门禁登记复核（含第四十八件工具总表重生成）。

## Phase D 收紧与收口

- [ ] **T031** 存量低于 300 MiB 后，`script-quota.txt` 的 `total_mb` 收紧为 300 并复跑门禁。
- [ ] **T032** 隔离期满凭 ykla 明示清理；收口复核与 changelog 落账。
