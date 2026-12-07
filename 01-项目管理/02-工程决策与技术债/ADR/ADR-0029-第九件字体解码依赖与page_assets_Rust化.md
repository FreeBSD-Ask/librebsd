# ADR-0029：第九件字体解码依赖与 page_assets Rust 化（woff2-patched＋ttf-parser）

- **状态**：已接受（2026-12-07，007-E 第九件前置裁定＋同日移植批收口：`dbtool audit-page-assets` 落地、A—E 五组 parity、E4 selftest 四用例 PASS）
- **日期**：2026-12-07
- **裁决人**：用户（ykla，裁定：路线取 A 纯 Rust 解码；deny.toml 允许清单新增 BSD-3-Clause；tgz 交叉核验移出 Rust 门禁；cargo-vet 随 bootstrap 完成后统一导入）
- **执行者**：007-E
- **复审日期**：2027-03-03（与 ADR-0027／0028 季度复审同日；或 woff2-patched／ttf-parser 换版时提前）
- **替代关系**：不替代 ADR-0027／0028（Rust 工程标准与供应链基线）；本 ADR 落地 ADR-0028 §1 第 2 条“依赖政策与许可门禁”在**字体解码依赖**上的具体选型，并据 ADR-0028 允许 deny.toml 允许清单增项（exceptions 仍空）。

## 1. 决策

1. **第九件 `audit_page_assets.py`（594 行）Rust 化采用 A 方案**：目录页内嵌 woff2 字体子集的解码与 cmap 提取改由纯 Rust 完成，门禁不再依赖 Python＋fontTools＋brotli 运行期。直接依赖 `woff2-patched 0.4.0`（Apache-2.0，`convert_woff2_to_ttf(&mut impl Buf) -> Result<Vec<u8>, DecodeError>`）＋`ttf-parser 0.25.1`（MIT OR Apache-2.0，读 cmap 码位集合）；传递依赖 bitvec／brotli／bytes／four-cc／safer-bytes／thiserror 随 Cargo.lock 锁定。
2. **B2 判据保持“独立解析”**：门禁自身解 woff2→TTF→cmap，不降级为哈希绑定；C 方案（清单＋哈希）不作回退。
3. **tgz 现场交叉核验（B4）移出 Rust 门禁**：Rust 门禁只认 `data/font-source-cmap.txt`；tgz 字体源核验留在 `font_subset_rebuild.py` 的维护模式，不新增 `flate2`／`tar` 依赖。
4. **`--refresh-source-cmap` 维护模式**留 Python 字体工具链，Rust 门禁只消费清单，不反向依赖 Python。
5. **deny.toml 允许清单新增 `BSD-3-Clause`**：brotli 7.0.0 声明 `BSD-3-Clause AND MIT`，为 permissive 无 copyleft，与既有 MIT／Apache 同类；补入后 allow＝六类，exceptions 保持空（逐条许可依据见 §2 与 deny.toml 注释）。
6. **cargo-vet**：新依赖随 `imports.lock` bootstrap 完成后统一导入 `supply-chain`（Mozilla／Google／Bytecode Alliance，ADR-0028 §1 第 3 条），不逐条限期豁免；vet 暂仍 `continue-on-error`。
7. **退役与回写**：parity（含 B1—B4 与 E 组）通过后退役 `audit_page_assets.py`，gate_registry 第九件 Entry→`audit_page_assets.rs`，run_gate_matrix py→db，ci.yml 第九件→dbtool，工具总表回写。

## 2. 形式主义审查

```text
形式：        Rust workspace 成员 dbtool 增加一条依赖面：目录页内嵌 woff2 字体子集的 Brotli 解压
              与表变换（woff2-patched）＋ cmap 码位提取（ttf-parser），服务第九件页面资产层完整性门禁；
               边界为“字体子集解码与字符覆盖判据”，不含业务逻辑。
矛盾：          不做的后果：第九件继续以 Python＋fontTools＋brotli 运行，运行期 Python 依赖不消失，
              不构成“退役”；Brotli 解压若手搓（unsafe 风险）不可接受。做的成本：新增约 7 个传递依赖、
              deny 允许清单增一项、Cargo.lock 变更、首次 spike 与 parity 验证。
正面：         能力：门禁真正独立于 Python；B2 独立解析保留；Windows／CI 纯 Rust 构建无 C 工具链。
              受益者：007-E 收口、目录页门禁维护者、CI。验证：spike 逐码位一致（§spike）＋
              cargo deny check（licenses 六类全绿）＋ parity（B1—B4 与 E 组）＋ cargo test。
负面：         资源／维护成本：7 个新依赖与 Cargo.lock 更新；brotli 引入 BSD-3-Clause（已评估为
              permissive）；依赖审计面扩大。
承担者：       007-E 工作组。
过去依据：      2026-12-06 预研备忘（`page_assets字体解码依赖预研-20261206.md`）四方案对比与联网核实的
              crate 版本／许可／下载量；本批 `_tmp` 独立 crate spike。
现在依据：      2026-12-07 spike 实测（§spike）：真树内嵌 woff2 解码后 cmap 2165 码位与 fontTools 4.62.1＋
              brotlicffi 逐码位一致（差集为空）；全新构建 11.66 s；woff2-patched 源码 0 处 unsafe。
              许可逐包实测见 §spike 表；deny.toml 允许清单增 BSD-3-Clause 后 licenses 判据满足。
将来失效条件： woff2-patched／ttf-parser 换版或弃用；brotli 大版本升（7→8）改许可；字体源换格式（非 woff2）；
              cargo-vet 转硬门禁时新依赖未导入 supply-chain。
0 信任校验：     版本号与许可一律 crates.io API＋`.crate` 源码实测，非记忆；解码正确性由 spike 逐码位
              比对得出，未跑通前不写“通过”；deny 允许清单增项附 brotli 7.0.0 实测依据。
自由影响：      依赖均为本地／CI 开源件；无新增运行期外部服务；字体解码在门禁本地完成，不上传任何字体数据。
安全和解：      威胁模型：恶意／被接管字体解码依赖、许可证污染、构建不可复现、字体子集解码错误致 B3 漏判。
              证据：woff2-patched 0 unsafe、spike 逐码位一致、deny licenses 六类全绿、Cargo.lock --locked、
              0 信任 crate 版本核实。代价：依赖审计面扩大（mitigation＝deny＋audit＋vet 三门禁，ADR-0028）。
              失效条件同上。
复审触发：       依赖换版或弃用；brotli 大版本升改许可；cargo-vet 转硬门禁时导入完成情况；
              字体源格式变更（woff2→其他）。
```

## 3. 理由

- A 使第九件门禁真正独立于 Python：预研备忘已述 B（Rust 壳调 Python）不构成退役、D（挂账）非长期之计；spike 已证 A 在真树字体上解码正确、cmap 逐码位与 fontTools 一致，风险（表变换边界）由 spike 消解。
- B2 保持“独立解析”是判据面不降级的关键：C 方案虽零依赖，但把 B2 降为哈希绑定，若重建工具缺陷则门禁无法独立发现；既然 spike 通过，无理由降级。
- tgz 交叉核验移出门禁：B4 的 tgz 现场核验需 `flate2`＋`tar` 两依赖，而其价值（核验源字体未变）已由 `font_subset_rebuild.py` 在重建时承担；Rust 门禁消费 `data/font-source-cmap.txt` 即可，判据面不弱化。
- deny 允许清单增 BSD-3-Clause 而非 exception：BSD-3-Clause 是 permissive 无 copyleft，与既有五类同类；deny.toml 注释已将“出现再加”列为既定路径，exceptions 保持空符合 ADR-0028 政策。
- cargo-vet 不逐条豁免：vet 尚未生成 `imports.lock`（CI `continue-on-error`），逐条写豁免无实际约束对象；随 bootstrap 完成后统一导入 `supply-chain` 与 ADR-0027／0028 口径一致。

## 4. 替代方案

- **B（Rust 壳调 Python fontTools）**：行为与现脚本一致、无解码风险，但 Python＋fontTools＋brotli 运行期依赖不消失，不构成“退役”，相对现状无实质收益；已排除。
- **C（预计算清单＋哈希绑定）**：零新依赖，但 B2 从独立解析降为信任重建工具＋哈希绑定，若重建工具缺陷门禁无法独立发现；保留为 A 失败时的回退，本次不取。
- **D（挂账维持 Python）**：第九件继续 Python 运行、标“依赖未决”；不推荐长期维持，本次不取。
- **换旧 woff2 栈（brotli 3.x，MIT OR Apache-2.0，免增 BSD-3-Clause）**：需降级到依赖 brotli 3.x 的旧 woff2 版本，依赖更旧、表变换实现可能不同，须重新 spike；本次不取（ykla 裁定允许清单增项）。

## 5. spike 证据（2026-12-07，`_tmp` 独立 crate，不入库、不进仓依赖）

| 实测项 | 结果 |
| ------ | ---- |
| 解码正确性 | Rust（woff2-patched 0.4.0 解 TTF＋ttf-parser 0.25.1 取 cmap）**2165 码位与 fontTools 4.62.1＋brotlicffi 逐码位一致**（同文件同码位集，差集为空） |
| 构建 | 全新 `cargo build --release` 11.66 s（含 7 个新依赖首编） |
| unsafe | `woff2-patched-0.4.0/src` 0 处 `unsafe` |
| 许可 vs deny.toml 允许清单 | woff2-patched Apache-2.0、ttf-parser MIT OR Apache-2.0、bitvec MIT、bytes／safer-bytes MIT、four-cc MIT/Apache-2.0、thiserror MIT OR Apache-2.0——均在原五类内；**brotli 7.0.0 `BSD-3-Clause AND MIT`，须增 BSD-3-Clause** |
| cargo-vet | CI 仍 bootstrap 例外（`continue-on-error`），非硬门禁 |

## 6. 影响面

- `deny.toml` 允许清单＋1（BSD-3-Clause），exceptions 仍空；`Cargo.toml`＋2 直接依赖；`Cargo.lock` 随首次构建更新。
- `.github/workflows/ci.yml` 第九件→dbtool（移植批）；依赖安装步骤不变（依赖在 Cargo.lock，CI 用 `--locked`）。
- `audit_page_assets.py` 移植批退役；`build_tool_registry.py` 重生成工具总表（第九件行 594→Rust）。
- 本文不改任何脚本、门禁或 CI 的行为；`audit_page_assets.py` 原样保留至移植批。

## 7. 复审

季度复审随 ADR-0027／0028（2027-03-03）；或 woff2-patched／ttf-parser／brotli 换版、cargo-vet 转硬门禁、字体源格式变更时提前复审。移植批收口时把本 ADR 状态由“草案”转“已接受”并同步工程决策 index.md。
