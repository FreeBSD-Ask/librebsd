# 计划：存储与运行时治理（010）

## 1. 技术路线

### 1.1 根清单与根目录拦截

- 新增 `00-编纂规则与格式规范/01-规则/脚本与命令/root-manifest.tsv`（列：`entry`／`type`／`status`／`owner`／`purpose`／`lifecycle`／`retention`）。
  - 覆盖 2026-12-21 根目录实况：12 个编号目录、`specs/`、`review_logs/`、`旧大纲-20261023/`、`script/`、历史隐藏工具目录（可选运行态）与全部根级跟踪文件。
  - `status=tracked` 为必需项；`ignored`／`runtime`／`temp` 为可选项（缺失不报错，出现须在册）。
- `git_commit_gate.py`：
  - 新增 `load_root_entries()`：优先读仓库根 `root-manifest.tsv`，缺失时退回内置兜底（仅自检）；`.git` 自动允许。
  - B2 对 `new_paths` 取首段查集合，根级文件与新根目录内任意路径均拒；`APPROVED-BY-OWNER:` 仍放行。
  - selftest 调整原依赖非白名单根目录的夹具为 `01-项目管理/...`，并增“新根目录拒／批准放行”两用例。

### 1.2 `dbtool audit-temp-residue` 扩展（Rust）

- `temp_residue.rs` 新增 `check_root_manifest()`：读清单，比对物理根条目；未登记与必需缺失分行报出；可选运行态缺失忽略。
- 新增 `check_script_quota()`：读 `script-quota.txt` 的 `total_mb`；`--scope all` 时递归统计 `script/` 字节数，超限报 `script 配额超限`。
- 两种 `scope` 都执行根清单检查；`--scope all` 追加配额检查；selftest 增根清单正负例与配额正负例。
- 重建 `cargo build --release --locked -p dbtool`，释放二进制位于 `rust/target/release/dbtool.exe`。

### 1.3 `script/` 配额与生命周期

- `script-quota.txt`：`total_mb=650`（过渡上限）、`target_mb=300`、`session_ttl_hours=24`、`cache_ttl_days=7`、`quarantine_ttl_days=30`。
- 新会话临时产物统一置 `script/_session/<YYYYMMDD-HHMMSS>-<id>/`；存量由其他会话按既有 cleanup 流程处置，本批不删不移。
- 存量压低后另批把 `total_mb` 收紧为 300。

### 1.4 治理载体与登记

- 新建 010 建议书与 `specs/010-storage-runtime-governance/` 四件套；`specs/README.md` 增 010 行；第四十九件校验配对与编号。
- 同步 `流程规则/03-文件、编码与路径.md` 根目录节、`工程实践规则.md` §12、`gate_registry.rs` 第四十件描述与 AGENTS 相关登记面。
- CI 在文本与格式层加入 `dbtool audit-temp-residue --scope repo`（Phase C 接线）。

## 2. 测试策略

| 层 | 内容 |
| ---- | ---- |
| B2 selftest | `git_commit_gate.py --selftest`：42 例含新根文件、新根目录批准／拒收 |
| 第四十件 selftest | `dbtool audit-temp-residue --selftest`：原四类＋根清单正负例＋配额正负例 |
| 实树 | `--scope repo` 与 `--scope all` 均 PASS；当前配额 618.7／650 MiB |
| spec 配对 | `dbtool audit-spec-pairing --check` |
| Rust 质量 | `cargo fmt --check`、`cargo test -p dbtool`、`audit-rust-unsafe` |
| 规则与文档 | `audit-rule-modality`、`audit-rule-dup`、`audit-proofread-forms`、`md-quote-glyphs` |

## 3. 迁移顺序

1. 建 `root-manifest.tsv` 与 `script-quota.txt`，核对待测现况。
2. 改 `git_commit_gate.py` B2 并跑 `--selftest`。
3. 改 `temp_residue.rs`，重建 release，跑 selftest 与两种 scope。
4. 写 010 建议书与四件套，补 `specs/README.md`，跑第四十九件。
5. 同步规则、gate_registry、AGENTS、CI，跑相关门禁。
6. 记 changelog，留待 Phase B 迁移清单。

## 4. 回退

- 每步改动均为文本与代码，回退＝`git revert` 对应提交；不涉及数据、不涉及删除、不建旁路副本。
- 若新门禁误报阻塞在途批次，可临时在清单补登合法条目（须 ykla 明示）或回退该判据提交，不得绕过 hook。
