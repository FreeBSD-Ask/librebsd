# ADR-0032：Rust 直接依赖主版本升级（sha2 0.11、walkdir 3）

- **状态**：已接受（2026-12-15，ykla 令“全部继续，工具全部升级”）
- **日期**：2026-12-15
- **裁决人**：ykla
- **执行者**：主代理
- **复审日期**：2027-03-15
- **替代关系**：接续 ADR-0031（补丁级升级）；不替代 ADR-0027／ADR-0028（工程标准与供应链基线）。

## 1. 形式

- **决策**：两个直接依赖升到 crates.io 最新稳定版：

| 包 | 旧 | 新 | 连带 |
| -- | -- | -- | ---- |
| sha2 | 0.10.9 | 0.11.3 | digest 0.11.3、crypto-common 0.2.2、hybrid-array 0.4.16、cpufeatures 0.3.2；移除 generic-array、version_check |
| walkdir | 2.5.1 | 3.1.1 | — |

- 其余直接依赖经 crates.io API 逐项核对（2026-12-15）均已为最新稳定版：anyhow 1.0.105、chrono 0.4.46、clap 4.6.10、flate2 1.1.11、regex 1.13.2、serde 1.0.230、serde_json 1.0.157、ttf-parser 0.25.1、woff2-patched 0.4.0。
- **代码适配**：sha2 0.11 的 `finalize()` 返回 `hybrid_array::Array`，不再实现 `LowerHex`。新增 `crates/dbtool/src/hashhex.rs`（`hex(&[u8])`），七处 `format!("{:x}", h.finalize())` 改为 `crate::hashhex::hex(h.finalize().as_ref())`；`build_zola` 的 `[u8;32]` 转换照常可用。

## 2. 矛盾

不升级：sha2 0.10 与 walkdir 2 已非当前主线，长期停留在旧分支会积累安全与兼容债务，且违背“工具全部使用最新版本”的要求。升级：sha2 的 digest 0.11 是不兼容变更，需逐处改代码；walkdir 3 的主版本变更需回归所有遍历行为。

## 3. 正面

- 直接依赖与上游主线对齐（后续补丁与安全修复可直达）。
- 移除 `generic-array`／`version_check` 两个传递依赖，依赖图更小。
- 统一的 `hashhex::hex` 消除了各模块自写十六进制转换的重复。

## 4. 负面

- digest 0.11 生态仍在迁移期，若其他工具链组件依赖 0.10 会在同一二进制中出现两份 digest（本工作区实测无冲突）。
- sha2 输出类型改变会影响任何外部消费者；本项目只有内部调用。

## 5. 验收

| 判据 | 结果 |
| ---- | ---- |
| `cargo check --workspace` | PASS |
| `cargo fmt --all -- --check` | PASS |
| `cargo clippy --workspace --all-targets -- -D warnings` | PASS |
| `cargo test --workspace` | PASS（171 项，0 失败） |
| `dbtool build-zola` 全量输出与迁移前对照 | 逐字节全等（升级前后输出不变） |

## 6. 回退

- `git revert` 本批 `Cargo.toml`／`Cargo.lock`／代码适配提交；不涉及数据。

## 7. 0 信任校验

- 最新版本取自 crates.io API（`max_stable_version`），不凭记忆。
- 升级后逐条实跑质量链，结果回填 §5，不预填。
- 生成器输出以 TS 版为真值做 `diff -r`，确保依赖升级未改变行为。

## 8. 将来失效条件

1. sha2／walkdir 发布新的主版本，须另立 ADR；
2. 依赖图出现 digest 双版本并导致类型不兼容；
3. `cargo audit` 对新版本报出公告；
4. 2027-03-15 定期复审。

## 9. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| digest 0.11 生态迁移风险 | 主代理 | 每次依赖升级 |
| walkdir 3 行为差异 | 主代理 | 本批回归 |

## 10. 过去依据

- ADR-0027（Rust 工程标准与供应链基线）：版本变更先走 ADR；
- ADR-0031（补丁级升级）：同日先完成 semver 兼容范围内升级；
- `engineering-standards.txt` 的变更纪律。

## 11. 现在依据

- 2026-12-15 crates.io API 实测各直接依赖最新稳定版；
- 升级后 `cargo check`／`fmt`／`clippy`／`test` 逐条通过（§5）；
- `build_zola` 全量对照以 TS 版输出为真值。

## 12. 自由影响

- 不影响读者可见界面与书稿内容；只影响构建期依赖。
- 锁文件入库，`--locked` 构建，CI 可复现。

## 13. 安全和解

- 威胁模型：旧依赖分支不再接收安全修复；新版本引入回归。
- 证据：`Cargo.lock` 入库＋`cargo audit`／`cargo deny`／`cargo vet`（CI）；回归由 171 项测试与生成器逐字节对照承担。
- 代价：主版本升级的行为差异风险，由回退通道兜底。

## 14. 复审触发

- 上游发布新版；
- 质量链或对照出现回归；
- `cargo audit` 报告；
- 2027-03-15 定期复审。
