# ADR-0028：Rust 供应链门禁工具链与落点（cargo-deny／cargo-audit／cargo-vet／SBOM）

- **状态**：草案（2026-12-04，007-E-6 任务 A 子代理 P4 起草，待 ykla 确认 §6.6.6 后转“已接受”）
- **日期**：2026-12-04
- **裁决人**：用户（ykla，已确认 §6.6.6：SBOM 输出＝Protobom sbom-convert 0.0.8；cargo-vet 挂 Mozilla／Google／Bytecode Alliance）
- **执行者**：007-E-6 任务 A 子代理 P4
- **复审日期**：2027-03-03（与 ADR-0027 季度复审同日；或任一工具版本变更、SBOM 标准换版时提前）
- **替代关系**：不替代 ADR-0027（Rust 工程标准与供应链基线）；本 ADR 是 ADR-0027 §1 第 5 条“SBOM 工具待选”的落地与补齐，仅新增供应链门禁的工具选型、版本钉定与验收判据，与 ADR-0027 无冲突。

## 1. 决策

1. **SBOM 工具链（补 ADR-0027 §1 第 5 条）**：SPDX 3.0.1 主产物由 **Protobom `sbom-convert` 0.0.8**（官方支持 SPDX 3.0.1 JSON-LD 输出的 prebuilt 二进制，无 Go／JVM 运行时）从 `cargo-sbom` 0.10.0 生成的 SPDX 2.3 JSON 转换得到；`cargo-sbom` 0.10.0 只作上游生成器，不单独作 SBOM 主工具。产物只进 CI artifact，不入库。
2. **依赖政策与漏洞门禁**：`cargo-deny 0.22.2`（advisories／licenses／bans／sources 四节，`deny.toml` 入库）与 `cargo-audit 0.23.0`（RustSec 漏洞库运行时拉取）并行，二者判据面不同、互不替代。
3. **人工审计**：`cargo-vet 0.10.3` 挂 Mozilla／Google／Bytecode Alliance 三个公开审计源（`config.toml` imports），`audits.toml` 只录真实审计结论，`imports.lock` 由 `cargo vet` 联网生成，不应手写伪造。
4. **cache 只读比对**：`dbtool cache check` 只读比对 `cache-budget.txt` 预算，超限 exit 1，不写盘；预算键 `total_mb`／`debug_mb`／`release_bin_mb`／`sbom_mb`／`docs_mb` 为唯一机读口径（见 `cache-budget.txt`）。
5. **gc dry-run 语义**：`dbtool gc` 缺省扫描只出 dry-run 清单，`--apply` 才删除；删除走白名单正向（`rust/target/{release,debug}`、`script/**/target`、`*.dSYM`、`*.pdb`、`__pycache__`、`rust/target/**/*.tmp`），删前校验路径在仓库根内且不命中禁删前缀，遇占用逐项 SKIP；旁路副本与临时残留仍归第三十六／四十件既有门禁，不另立判据。
6. **CI 落点与例外**：供应链四门禁在 `.github/workflows/ci.yml` 的 `rust-quality` 作业接线；版本与 sha256 一律取 `engineering-standards.txt` 单点声明。cargo-vet 暂以 `continue-on-error` 引导（`imports.lock` 落库后转硬门禁）；本机 cargo-audit 因 git 拉取 RustSec 库网络不通而暂不复现，如实记 BLOCKED-NETWORK，不在 CI 之外虚报结论。

## 2. 形式主义审查

```text
形式：        Rust workspace（3 成员）的供应链门禁工具链与落点：SBOM 生成链、
              依赖政策、漏洞库、人工审计源、缓存只读比对、gc dry-run 语义与 CI 接线；
               边界为“供应链工具选型与执行判据”，不含业务逻辑。
矛盾：         不做的后果：SBOM 无选定工具（ADR-0027 记为待选）、deny 配置未实跑验证、
               vet 审计源未挂、cache 与 gc 的读写语义不清。做的成本：四工具安装与 CI 耗时、
              网络依赖（RustSec／审计源）、首次审计成本。
正面：         能力：任一依赖变更可在提交前判许可／漏洞／来源；SBOM 出 SPDX 3.0.1 产物；
              缓存可只读自检、清理可 dry-run。受益者：Rust 工具链维护者、门禁与 CI、后续 007-E 收口。
              验证：cargo deny check（本机实跑 PASS）＋cargo audit（BLOCKED-NETWORK）＋重审四态表。
负面：         资源／维护成本：四工具链安装与定期更新；cargo-audit 依赖 git 拉取 RustSec 库（当前网络不通）；
              cargo-vet 首次审计成本高。承担者：007-E-6 任务 A 工作组。
过去依据：      ADR-0027 §1 第 5 条“SBOM 工具待选”与 §11“cargo search”实测；本批 deny.toml 首次实跑。
现在依据：      2026-12-04 本机实测：cargo-deny 0.22.2、cargo-audit 0.23.0、cargo-vet 0.10.3（已装）、
              cargo-sbom 0.10.0 可取；`cargo deny check` 四节全绿（advisories ok／bans ok／licenses ok／sources ok，
              仅余 wildcard 与 duplicate 两条非阻断 warning）。SBOM＝SPDX 3.0.1；sbom-convert 0.0.8；
              工具版本与 Linux 包 sha256 取 engineering-standards.txt。
将来失效条件：上游工具换版或弃用；SBOM 标准换版（SPDX 4.x）；RustSec 库 git 端点长期不可达；
              cargo-deny／cargo-vet 配置 schema 升级；CI 平台更换取消 actions/cache。
0 信任校验：    版本号一律实测（`cargo -V`／`cargo deny --version`／`cargo audit --version`／crates.io）；
              许可证清单由 deny 实跑得出；未实跑项标 BLOCKED-NETWORK／BLOCKED-TOOL，不写“已通过”；
              sha256 与版本取 engineering-standards.txt，不手抄。
自由影响：      工具均为本地／CI 开源或 prebuilt 件；SBOM 走 artifact 不写入版本史；
              缓存只读、清理 dry-run，默认不删除。
安全和解：      威胁模型：恶意／被接管依赖、许可证污染、来源替换、构建不可复现、SBOM 缺失或版本不符。
              证据：deny 四节、vet 审计源、Cargo.lock 与 --locked、SPDX 3.0.1 SBOM 产物。
              代价：维护与首次审计成本。失效条件同上。
复审触发：      任一工具版本变更；SBOM 标准换版；新增依赖越出许可证允许清单或引入未豁免漏洞；
              RustSec git 端点不可达需改拉取方式；dbtool gc 落地改变清理边界。
```

## 3. 理由

- ADR-0027 已定 SBOM 格式＝SPDX 3.0.1、依赖政策用 cargo-deny、引入 cargo-vet，但把“SBOM 输出工具”留为待定。本批据 ykla §6.6.6 确认补齐：选 Protobom sbom-convert 0.0.8，理由是其为官方支持 SPDX 3.0.1 输出的 prebuilt 二进制（不引入 Go／JVM 运行时），与工程标准基线（engineering-standards.txt `standard.spdx.tool`）一致；cargo-sbom 仅 2.3，故只作上游生成器。
- deny／audit／vet 三者并行：政策（deny 四节）／已知漏洞（audit 对 RustSec）／人工审计（vet 对公开审计源）判据面不同、互不替代；vet 挂公开审计源可用较低成本覆盖常见依赖。
- cache 只读比对与 gc dry-run 分工，使预算自检与清理互不越权：只读不写盘保证 `cache check` 无副作用；`--apply` 才删保证默认安全。
- 本机 cargo-audit git 拉取 RustSec 库网络不通（连接重置／超时），如实记 BLOCKED-NETWORK；同一 RustSec 库由 cargo-deny 的 advisories 检查成功拉取，故漏洞面未被完全掩盖，但 cargo-audit 本地结论待网络恢复后补跑。

## 4. 替代方案

- **SBOM 用 cargo-sbom（SPDX 2.3）直接出**：与 3.0.1 决策冲突，且缺 3.0.1 结构化能力；不选。
- **SBOM 用 Microsoft SBOM Tool／tools-java（SPDX/JSON）**：会引入 .NET／JVM 运行时，增加 CI 体积与依赖面；不选。
- **只做 cargo deny，不引 cargo-audit**：deny 用自带 advisories 数据源，audit 用 RustSec 库独立核对；二者数据源与失败面不同，留 audit 可交叉印证；不选。
- **cache check 允许写盘或 gc 缺省删除**：违反只读／dry-run 安全默认；不选。

## 5. 影响

- **需求／任务**：补齐 ADR-0027 §1 第 5 条；落地 §6.6.6 已确认工具与审计源；供任务 B 在 ci.yml 复核接线。
- **代码／数据／契约**：新增／更新 `deny.toml`（豁免与允许清单）、`ADR-0028`；不改业务源码（本批不改 Cargo.toml，wildcard 降级与 publish 归后续批）；`engineering-standards.txt` 工具状态标注随安装结果更新（后续批）。
- **资源／性能／安全**：CI 增加 SBOM 生成与四门禁耗时；供应链判据前移；SBOM 产物 30 天 retention 不入库。
- **文档／迁移**：`rust/README.md` 增补供应链门禁运行说明（后续批）；ADR-0027 §1 第 5 条“工具待选”由本 ADR 收敛。

## 6. 复审

- 复审日期：2027-03-03。
- 触发条件：工具版本变更；SBOM 标准换版；新增依赖越出允许清单或引入未豁免漏洞；RustSec git 端点不可达需改拉取方式；`dbtool gc` 落地。

## 7. 实施状态（2026-12-04，本批）

| 项 | 状态 | 证据 |
| -- | ---- | ---- |
| 工具安装 | 已装 | cargo-deny 0.22.2、cargo-audit 0.23.0（cargo-vet 0.10.3 既有）；cargo-sbom 未装（走 CI） |
| deny 四节实跑 | 已 PASS | `cargo deny check`：advisories ok／bans ok／licenses ok／sources ok，exit 0 |
| 依赖豁免登记 | 已落 | `deny.toml` advisories.ignore：RUSTSEC-2026-0543（chrono，expiry 2027-03-03）、pin-project-lite@0.2.18（yanked） |
| 许可证允许清单 | 已收敛 | 实测出现 MIT／Apache-2.0／BSD-2-Clause／Unicode-3.0／Unlicense 五类；BSD-2-Clause 在列 |
| bans wildcard | 降级为 warn | 私有面 path 依赖被误判 wildcard；allow-wildcard-paths 因无 publish=false 不适用；彻底修复（加 publish=false 或版本号）归后续批 |
| cargo audit 实跑 | BLOCKED-NETWORK | 本机 git 拉取 RustSec 库连接重置／超时，三次重试均失败；待网络恢复补跑 |
| cargo-vet | 已引入（bootstrap） | `supply-chain/config.toml` 挂三审计源；CI `continue-on-error` 引导，待 imports.lock 落库转硬门禁 |
| SBOM CI 接线 | 已存在，本批只核实 | ci.yml `rust-quality` 五步（cargo-sbom→SPDX2.3→sbom-convert→SPDX3.0.1→artifact）齐备；版本／sha256 钉定 |
| dbtool gc | 决策已定，实现归后续批 | 本 ADR §1 第 5 条；cache-budget 键已在 cache-budget.txt 预留 |
| 重审四态表 | 已完成 | 01-项目管理/02-工程决策与技术债/Rust工程管理重审-20261203.md §七（BLOCKED 项以本批实测更新） |

## 8. 版本钉定表（唯一源：rust/engineering-standards.txt）

| 工具 | 版本 | 拉取方式 | 校验 | 本批状态 |
| ---- | ---- | -------- | ---- | -------- |
| cargo-deny | 0.22.2 | cargo install --locked | 版本实测 | 已装 |
| cargo-audit | 0.23.0 | cargo install --locked | 版本实测 | 已装（DB 拉取 BLOCKED-NETWORK） |
| cargo-vet | 0.10.3 | cargo install --locked | 版本实测 | 已装（bootstrap） |
| cargo-sbom | 0.10.0 | cargo install --locked（CI） | 版本实测 | 未装（走 CI） |
| sbom-convert | 0.0.8 | GitHub Releases prebuilt（Linux x64） | sha256=90d3bbb13ed29eadb214ae2adbcdc5a26699000bf0898c0eebd3307b33c457ed | CI 接线已核 |
| SPDX 标准 | 3.0.1 | — | standard.spdx | 产物 grep 校验 3.0.1 |

## 9. 将来失效条件

- 项目转为对外发布的 crate，需按 SemVer／许可证对外承诺与发布流程重订本决策；
- SPDX 4.x 或 SLSA 2.x 成为主流且工具链不再支持 3.0.1／v1.2；
- cargo-deny／cargo-audit／cargo-vet 被上游弃用或配置格式不兼容；
- RustSec 库 git 端点长期不可达，需改离线快照或其他拉取方式（影响 cargo-audit 与 CI）；
- CI 平台不再提供 actions/cache 或改用其他缓存机制。

## 10. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| deny／vet 工具链安装与首次审计 | 007-E-6 任务 A 工作组 | 已完成／下一批 |
| CI 质量作业与 SBOM 接线复核 | 任务 B 工作组（workflows 唯一写者） | 任务 B 开工 |
| cargo-audit 本地实跑 | 007-E-6 任务 A 工作组 | 网络恢复后 |
| Cargo.toml publish=false／版本号补齐（wildcard 硬阻断） | 007-E-6 任务 A 工作组 | 后续批 |
| 标准换版与差异记录 | 007-E-6 任务 A 工作组 | 版本变更时 |

## 11. 过去依据

- 007-E-6 §6.6.6 已确认决策（ykla 令，2026-12-03/04）：SBOM 输出＝Protobom sbom-convert 0.0.8；
  cargo-vet 挂 Mozilla／Google／Bytecode Alliance；gc dry-run；cache 只读比对。
- ADR-0027 §1 第 5 条（SBOM 工具待选）、§11（cargo search 实测）。
- `engineering-standards.txt`（standard.spdx／tool.* 单点声明）。

## 12. 现在依据（2026-12-04 本批实测）

- cargo-deny 0.22.2、cargo-audit 0.23.0、cargo-vet 0.10.3 可取并本地安装；cargo-sbom 0.10.0 走 CI。
- `cargo deny check`（rust 工作区）：advisories ok／bans ok／licenses ok／sources ok，exit 0；非阻断 warning 2 条（wildcard、duplicate syn）。
- 依赖豁免：`deny.toml` advisories.ignore 两条——RUSTSEC-2026-0543（chrono 0.4.45 unmaintained，INFO 级，expiry 2027-03-03）、pin-project-lite@0.2.18（上游 yanked，0.2.19 可升）。
- cargo-audit 实跑：git 拉取 `https://github.com/RustSec/advisory-db.git` 连接重置／超时，三次重试均失败，标 BLOCKED-NETWORK。

## 13. 0 信任校验

- 版本与许可证不引记忆：全部由命令输出生成；未安装工具标 BLOCKED-TOOL／BLOCKED-NETWORK，不写“已通过”。
- cargo-audit 结论未生成即不落条目，不应占位式伪造；漏洞面以 cargo-deny advisories（同源 RustSec）为准，待 audit 补跑后交叉印证。
- SBOM 与审计结论未生成即不落条目；deny 豁免逐条带 reason／expiry，不以“待补”占位。

## 14. 自由影响

- 提高：SBOM 出 SPDX 3.0.1 结构化产物；依赖可审计、许可证可判、标准可机读；缓存只读、清理可 dry-run。
- 降低：首次接入成本；cargo-vet 未覆盖依赖可能阻断构建（可用明确豁免解除）；cargo-audit 依赖网络拉取 RustSec 库。
- 不改变：业务代码、数据库与语料、既有备份策略。

## 15. 安全和解

- 与“不引入 unsafe”和解：本 ADR 不新增源码；工具链属外部依赖，由 deny／audit 报告其风险，不作零承诺。
- 与“不建定时任务”和解：质量作业只在批次与 CI 触发，不设本地定时。
- 与“不伪造结论”和解：audit 未跑成即记 BLOCKED-NETWORK；vet imports.lock 留空或由工具生成，不手写伪造。

## 16. 复审触发

- 2027-03-03 定期复审；或工具版本变更、SBOM 标准换版、许可证允许清单变更、RustSec git 端点不可达需改拉取方式、`dbtool gc` 落地、CI 缓存键调整、cargo deny／vet 配置 schema 升级。
