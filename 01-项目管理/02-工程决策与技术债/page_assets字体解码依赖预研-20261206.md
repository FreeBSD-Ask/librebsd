# page_assets 字体解码依赖预研（2026-12-06）

> **性质**：预研备忘，**非 ADR**，不改变任何门禁行为。供 ykla 裁定后决定是否立 ADR-0029 并开工第九件 Rust 化。
> **触发**：007-E §6.8 簇B 续收官阶段，第九件 `audit_page_assets.py`（594 行）为剩余 wired 件中唯一受 woff2／brotli 解码依赖阻塞者。

## 1. 判据面与阻塞点

第九件 B 组须解析目录页内嵌 woff2 字体子集：

- **B1**：`assets/doc.css` 中 `@font-face` 恰 1 片，`src` 为 data:font/woff2 URI；
- **B2**：内嵌 woff2 可解析、cmap 非空；
- **B3**：页面字符集（`index.html` 可见文本 ∪ `catalog.json` 字符串值 ∪ `doc.js`／`theme-preset.js` 源码字符）中，源字体有而内嵌件缺失者判 FAIL；
- **B4**：`data/font-source-cmap.txt` 存在且自洽；字体源 tgz 在场时交叉核验（缺失仅 INFO）。

阻塞点：woff2 是 **Brotli 压缩 ＋ 表变换**格式，不引入 Brotli 解压无法取得 cmap。现行实现依赖 Python `fontTools==4.62.1`＋`brotli==1.2.0`（CI 安装见 `.github/workflows/ci.yml` 第 44—48 行；脚本调用见第 113 行）。

## 2. 候选方案

### A. 纯 Rust 解码（woff2-patched ＋ ttf-parser）

- `woff2-patched 0.4.0`：Apache-2.0，2025-02 更新，约 14.8 万下载；源码实测 **0 处 `unsafe`**，提供 `convert_woff2_to_ttf(&mut impl Buf) -> Result<Vec<u8>, DecodeError>`；传递依赖 bitvec ^1／brotli ^7／bytes ^1／four-cc ^0.4／safer-bytes ^0.2／thiserror ^1。
- `ttf-parser 0.25.1`：MIT OR Apache-2.0，约 1.55 亿下载，`rust-version 1.63`；读取 cmap 码位集合。
- 优点：门禁真正独立于 Python；Windows／CI 均为纯 Rust 构建，无 C 工具链。
- 成本：新增约 7 个传递依赖，须过 `deny.toml` 许可核对与 `cargo-vet` 审计（或带期限豁免）；若保留 B4 的 tgz 现场交叉核验，还需 `flate2`＋`tar` 两依赖。
- 风险：woff2 表变换边界（glyf／loca 变换）需 spike 验证；四个候选 crate 均未见本项目使用先例。

### B. Rust 壳调用 Python fontTools

- 优点：行为与现脚本完全一致，无解码风险。
- 缺点：Python＋fontTools＋brotli 运行期依赖不消失，不构成“退役”；相对现状无实质收益。
- 结论：不推荐。

### C. 预计算清单＋哈希绑定

- `font_subset_rebuild.py`（字体子集重建工具本就是 Python／fontTools）在重建时产出 `data/font-embedded-cmap.txt` 与内嵌 woff2 的 sha256；Rust 门禁验证：①内嵌 blob 哈希 == 清单记录 ②页面字符 ⊆ 清单 cmap ③B4 源清单存在且自洽。
- 优点：**零新依赖**；B3 覆盖度判据（大纲新增汉字未入子集即回归）不弱化。
- 缺点：B2 从“门禁独立解析”降为“信任重建工具＋哈希绑定”；若重建工具自身缺陷，门禁无法独立发现。
- 结论：可作 A 失败时的回退方案。

### D. 挂账，维持 Python

- 第九件继续以 Python 运行，007-E 该项标记“依赖未决”。不推荐长期维持。

## 3. 对比矩阵

| 维度 | A 纯 Rust | B Python 壳 | C 清单＋哈希 | D 挂账 |
| ---- | --------- | ----------- | ------------ | ------ |
| 新依赖 | 约 7 个（＋2 若留 tgz） | 0（沿用 Python） | 0 | 0 |
| 许可 | 全为 MIT／Apache／BSD 系，待 deny 实测 | 既有 | 无新增 | 无 |
| cargo-vet 成本 | 需审计或限期豁免 | 无 | 无 | 无 |
| B2 独立解析 | 保留 | 保留 | 降为哈希绑定 | 保留（Python） |
| 运行期外部工具 | 无 | Python＋fontTools | 无 | Python＋fontTools |
| Windows 构建 | 纯 Rust | 无关 | 纯 Rust | 无关 |
| 回滚 | 撤依赖即可 | 无变化 | 无变化 | — |

## 4. 联网核实记录（2026-12-06）

0 信任口径：以下版本／许可／依赖为 crates.io API 与 `.crate` 源码包实测，非记忆；**未验证运行时解码正确性**（未做 spike）。

| crate | 版本 | 许可（声明／实测） | 下载量 | 备注 |
| ----- | ---- | ------------------ | ------ | ---- |
| woff2-patched | 0.4.0 | Apache-2.0 | 约 148 490 | 源码含 LICENSE，`src/` 0 处 unsafe |
| ttf-parser | 0.25.1 | MIT OR Apache-2.0 | 约 155 483 443 | rust-version 1.63 |
| brotli（woff2-patched 传递） | ^7 | BSD-3-Clause/MIT 系 | — | 由 brotli-decompressor 生态提供 |
| four-cc（传递） | ^0.4 | 声明 MIT/Apache-2.0（crates.io API 未回显，源码 Cargo.toml 有） | — | 源内 1 处 unsafe，按第三方审计处理 |

其他候选：`woff2 0.3.0`（2022，brotli 3.x，较旧）、`woofwoof 1.0.2`（MIT/Apache，带 `cc` 构建依赖）、`woff2-no-std 0.3.4`（Apache-2.0，面向 no_std）。均不如 woff2-patched 与现行依赖树匹配。

## 5. 建议

1. **目标态取 A**：`woff2-patched 0.4.0`＋`ttf-parser 0.25.1`，先做一次 spike——用现有内嵌 woff2 解出 cmap，与 fontTools 输出**逐码位比对**；同时跑 `cargo deny check licenses` 与 `cargo vet` 评估增量成本。
2. spike 通过 → 立 **ADR-0029**（字体解码依赖与第九件 Rust 化），随后移植并全量 parity；
3. spike 失败或审计成本不可接受 → 转 C（清单＋哈希），B2 判据披露降级理由；
4. B 不作为候选；D 仅作挂账。

## 6. 开放问题（待 ykla 裁定）

1. **tgz 现场交叉核验**是否保留：保留需加 `flate2`＋`tar`；建议门禁只认 `data/font-source-cmap.txt`，tgz 核验留在重建工具维护模式。
2. **`--refresh-source-cmap` 维护模式**归属：建议留在 `font_subset_rebuild.py`（Python 字体工具链），Rust 门禁只消费清单。
3. **cargo-vet**：新增依赖走公开审计源导入，还是逐条限期豁免？需与 ADR-0027／0028 口径一致。
4. **判据降级容忍度**：若最终只能取 C，B2 由“独立解析”降为“哈希绑定”是否可接受？

## 7. 影响面

- 本文不改任何脚本、门禁或 CI；`audit_page_assets.py` 原样保留。
- 裁定后动作顺序：ADR（若取 A）→ spike 证据入 ADR → 移植 `audit_page_assets.rs` → parity（含 B1—B4 与 E 组）→ 退役与工具总表回写。

## 8. A 方案 spike 实测（2026-12-07）

一次性 `_tmp` 独立 crate（不入库、不进仓依赖），从真树 `index.html` base64 解出内嵌 woff2，用 `woff2-patched 0.4.0` 解 TTF、用 `ttf-parser 0.25.1` 取 cmap：

| 实测项 | 结果 |
| ------ | ---- |
| 解码正确性 | Rust 解码后 cmap **2165 码位与 fontTools 4.62.1＋brotlicffi 逐码位一致**（基线同文件同码位集，差集为空） |
| 构建 | 全新 `cargo build --release` 11.66 s（含 7 个新依赖首编） |
| unsafe | `woff2-patched-0.4.0/src` 源码 0 处 `unsafe`；传递依赖 unsafe 按第三方审计处理 |
| 许可 vs deny.toml 允许清单 | woff2-patched Apache-2.0、ttf-parser MIT OR Apache-2.0、bitvec MIT、bytes／safer-bytes MIT、four-cc MIT/Apache-2.0、thiserror MIT OR Apache-2.0——均在现允许清单内；**brotli 7.0.0 声明 `BSD-3-Clause AND MIT`，BSD-3-Clause 不在允许清单** |
| cargo-vet | CI 仍为 bootstrap 例外（`continue-on-error`，`imports.lock` 未生成），非硬门禁；新依赖待 bootstrap 完成后导入 `supply-chain` |

**结论**：A 方案技术上成立，B2“独立解析”可完整保留。唯一硬门禁成本是 `deny.toml` 允许清单须新增 `BSD-3-Clause`（deny.toml 注释已列为“出现再加”候选；补入须附本次实测依据，exceptions 保持空）。

## 9. 四问的 spike 后建议（待 ykla 最终裁定）

1. **tgz 现场交叉核验**：从 Rust 门禁移除（不加 `flate2`／`tar`），核验留在 `font_subset_rebuild.py` 重建模式；B3 覆盖度判据不弱化。
2. **`--refresh-source-cmap` 维护模式**：留 Python 重建工具，Rust 门禁只消费清单。
3. **cargo-vet**：新依赖随 bootstrap 完成后统一导入 `supply-chain`，无需逐条限期豁免；deny 侧只需补 `BSD-3-Clause` 一项。
4. **判据降级**：spike 通过，B2 无需降级（保持“独立解析”）；C 方案不作回退。
