# Rust 构建与缓存口径（007 T044—T046；ADR-0034 更新）

**作用**：统一 workspace 构建体积、target 目录、工具链口径与清理节奏。本件是操作说明，不替代 `Cargo.toml` profile、`rust-toolchain.toml` 与规则判据。
**日期**：2026-12-01｜**更新**：2026-12-26（LLVM 原生工具链，ADR-0034）｜**复审**：2027-03-26。

## 一、工具链（LLVM 原生，铁律见 `工程实践规则.md` §17）

- 宿主：`x86_64-pc-windows-gnullvm`（Rust stable，当前 1.101.0）；`rust-toolchain.toml` 钉定 stable 通道与 `rustfmt`、`clippy`、`llvm-tools` 组件。
- 链接与 C/C++ 编译：LLVM 工具（`llvm-mingw` 20261215 的 `x86_64-w64-mingw32-clang`、`llvm-ar`；`llvm-mingw` 基于 LLVM 23.1.8，无 GNU 工具链可执行文件）；本机级 `~/.cargo/config.toml` 设 `linker` 与 `CC_x86_64_pc_windows_gnullvm`／`CXX_...`／`AR_...`。
- 不使用 MSVC（`cl.exe`／`link.exe`／Windows SDK／VS Build Tools 与 `*-pc-windows-msvc` Rust 工具链已卸载）；不引入 GNU 工具（gcc／binutils／MSYS2／MinGW-GCC）。
- 版本单点：`engineering-standards.txt`；换版走 ADR 并同批更新。

## 二、构建

```text
cargo build --release --locked -p dbtool
cargo test --workspace --locked
```

- 统一使用 workspace 默认 `target/`；不按会话另设 `CARGO_TARGET_DIR` 或临时 target。
- release profile：`opt-level="s"`、`strip="symbols"`、`lto="thin"`、`codegen-units=1`、`incremental=false`、`debug=0`。
- dev profile：`debug=0`、`incremental=false`；仅用于短时诊断，不作为长期缓存。
- `target/` 已在 `rust/.gitignore` 排除，不应入库。

## 三、清理

```text
cargo clean --profile dev
cargo clean -p dbtool
dbtool cache check
dbtool gc
dbtool gc --apply
```

- 每批结束清理 `target/debug`；需要保留调试目标时，在任务记录登记原因、占用与清理时点。
- `dbtool cache check`：只读比对 `cache-budget.txt`，超限 exit 1，输出分档明细。
- `dbtool gc`：可再生垃圾分类扫描（缺省 dry-run）；`--apply` 才删除，白名单正向（`rust/target/{release,debug}`、`script/**/target`、`*.dSYM`、`*.pdb`、`__pycache__`、`rust/target/**/*.tmp`），删前校验路径在仓库根内且不命中禁删前缀，遇占用逐项 SKIP；旁路副本与临时残留仍归既有第三十六／四十件门禁。
- 临时演练 target（如 `script/.../target`）应在收口前删除，不留在项目树内。
- 全局 Cargo registry 属用户级缓存，只报告体积，不纳入项目清理。

## 四、预算

| 项 | 预算 |
| -- | ---- |
| 本批结束 `target/` | ≤400 MB（`cache-budget.txt` 的 `total_mb`） |
| `target/debug` | 0（`debug_mb`） |
| release 二进制 | ≤10 MB（`release_bin_mb`） |
| SBOM 缓存 | ≤16 MB（`sbom_mb`，预留键） |
| 文档构建缓存 | ≤64 MB（`docs_mb`，预留键） |
| `target/` 入库 | 0 |

**最近实测（2026-12-26，gnullvm，收口清理后）**：`dbtool cache check` 报 target 总 277.2 MB（预算 ≤400 MB；release 277.2 MB、debug 0.0 MB）、`dbtool.exe` 9.14 MB（≤10 MB 预算），PASS。切换工具链初测 release 656.7 MB 系旧 MSVC 产物残留，`cargo clean --release` 后重建即回落至 277.2 MB。

## 五、测量

```text
# 目录体积（Windows 可用 PowerShell 或等价脚本）
# 二进制
ls target/release/dbtool.exe
```

- 清理前后各测一次；记录总／debug／release／二进制。
- 超预算时先清 dev target 与可再生缓存，再评估 release 依赖；不删源文件、不删 `12-数据库备份/`。

## 六、例外

- 长时调试、性能剖析需要完整 debug 信息时，可临时改回 `debug=2`，但应在同批恢复 `debug=0` 并清理。
- 依赖升级导致 release 体积突增时，先审计新增依赖，再决定是否接受。

## 七、工具与标准指针

| 项 | 位置 | 口径 |
| -- | ---- | ---- |
| 标准版本单点声明 | `engineering-standards.txt` | OSPS／SLSA／SPDX 等版本与来源；换版走 ADR |
| 工具链钉定 | `rust-toolchain.toml` | stable＋rustfmt／clippy／llvm-tools |
| 依赖与许可证政策 | `deny.toml` | `cargo deny check` 四节（advisories／licenses／bans／sources） |
| 供应链审计 | `supply-chain/` | cargo-vet `config.toml`＋`audits.toml`＋`imports.lock` |
| 缓存预算自检 | `dbtool cache check` | 只读比对 `cache-budget.txt`，超限 exit 1 |
| 可再生垃圾清理 | `dbtool gc` | 缺省 dry-run；白名单见 §三，`--apply` 才删除 |
