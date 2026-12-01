# Rust 构建与缓存口径（007 T044—T046）

**作用**：统一 workspace 构建体积、target 目录与清理节奏。本件是操作说明，不替代 `Cargo.toml` profile 与规则判据。
**日期**：2026-12-01｜**复审**：2027-02-28。

## 一、构建

```text
cargo build --release -p dbtool
cargo test --workspace
```

- 统一使用 workspace 默认 `target/`；不按会话另设 `CARGO_TARGET_DIR` 或临时 target。
- release profile：`opt-level="s"`、`strip="symbols"`、`lto="thin"`、`codegen-units=1`、`incremental=false`、`debug=0`。
- dev profile：`debug=0`、`incremental=false`；仅用于短时诊断，不作为长期缓存。
- `target/` 已在 `rust/.gitignore` 排除，不应入库。

## 二、清理

```text
cargo clean --profile dev
cargo clean -p dbtool
```

- 每批结束清理 `target/debug`；需要保留调试目标时，在任务记录登记原因、占用与清理时点。
- 临时演练 target（如 `script/.../target`）应在收口前删除，不留在项目树内。
- 全局 Cargo registry 属用户级缓存，只报告体积，不纳入项目清理。

## 三、预算

| 项 | 预算 |
| ---- | ---- |
| 本批结束 `target/` | ≤500 MB |
| release 二进制 | ≤10 MB |
| `target/debug` | 0 或登记例外 |
| `target/` 入库 | 0 |

**本批实测（2026-12-01）**：`cargo clean --profile dev` 清 938.7 MiB；重建后 `target/` 393 MB（release 279 MB、debug 0）、`dbtool.exe` 2.4 MB、`dbtool-lock.exe` 821 KB，均低于预算。

## 四、测量

```text
# 目录体积（Windows 可用 PowerShell 或等价脚本）
# 二进制
ls target/release/dbtool.exe
```

- 清理前后各测一次；记录总／debug／release／二进制。
- 超预算时先清 dev target 与可再生缓存，再评估 release 依赖；不删源文件、不删 `12-数据库备份/`。

## 五、例外

- 长时调试、性能剖析需要完整 debug 信息时，可临时改回 `debug=2`，但应在同批恢复 `debug=0` 并清理。
- 依赖升级导致 release 体积突增时，先审计新增依赖，再决定是否接受。
