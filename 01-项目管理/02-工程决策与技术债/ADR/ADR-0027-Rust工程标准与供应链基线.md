# ADR-0027：Rust 工程标准与供应链基线

- **状态**：已接受（2026-12-03，ykla 令增 007-E-6 任务 A 并确认 §6.6.6 开放决策）
- **日期**：2026-12-03
- **裁决人**：用户（ykla，2026-12-03 令：“对项目涉及的 Rust 项目结构与工程管理进行全面优化……重点加强缓存管理、构建管理（含依赖与编译产物管理）以及垃圾清理机制……对既往全部相关内容进行重审”）
- **执行者**：007-E-6 任务 A 工作组
- **复审日期**：2027-03-03（季度复审；或任一标准版本变更、cargo 工具链换版时提前）
- **替代关系**：不替代 ADR-0025（DuckDB 2.0.1 升级）；本 ADR 只新增 Rust 工程与供应链条款，与 ADR-0025 无冲突。

## 1. 决策

1. **标准符合性两级口径**：Rust 生态规范（fmt／clippy／test／deny／audit／vet／unsafe 门禁）作**规范性硬门禁**，未过即 FAIL；ISO／IEC／GB 质量与过程模型作**信息性对照矩阵**，不设机械门禁，但须在重审文档中逐条给出“标准条款 ↔ 工程实践 ↔ 证据”。
2. **标准单点声明**：`00-编纂规则与格式规范/01-规则/脚本与命令/rust/engineering-standards.txt` 为 Rust 标准／工具版本／供应链基线的唯一机读源；换版一律先走 ADR 并同批更新该文件。
3. **依赖政策**：`rust/deny.toml` 入库，advisories／licenses／bans／sources 四节齐备；许可证允许清单按实测依赖核对，`exceptions` 只允许空或逐条带理由与失效时点。
4. **供应链审计**：引入 `cargo-vet`（0.10.3），`rust/supply-chain/config.toml` 挂 Mozilla／Google／Bytecode Alliance 公开审计源；`audits.toml` 只允许真实审计结论，`imports.lock` 由 `cargo vet` 联网生成，禁止手写伪造。
5. **SBOM**：格式采用 SPDX 3.0.1（2024-12 正式版）；产物只进 CI artifact，不入库；输出工具未选定前记为待定（候选 tools-java／Protobom／Microsoft SBOM Tool），`cargo-sbom` 仅 2.3 不作主工具。
6. **CI 缓存**：使用原生 `actions/cache` 手写键，键含 `Cargo.lock` 哈希与 toolchain 版本；不引入浮动第三方 action。
7. **缓存与清理分工**：`dbtool cache check` 只读比对 `cache-budget.txt` 预算；新增 `dbtool gc`（默认 dry-run，`--apply` 才删）只清可再生产物与构建缓存；旁路副本与临时残留仍归第三十六／四十件既有门禁，不另立判据。`dbtool gc` 的实现归任务 A 后续批（本批只落决策与验收标准）。
8. **构建纪律**：二进制项目提交 `Cargo.lock`，构建统一 `--locked`；release profile 维持 `opt-level="s"`／`strip="symbols"`／`lto="thin"`／`codegen-units=1`／`incremental=false`／`debug=0`；`unsafe_code = "forbid"` 维持（工程实践规则 §15）。

## 2. 形式主义审查

```text
形式：        Rust workspace（3 成员）的构建配置、缓存预算、依赖与供应链政策、清理机制、
              标准声明与 CI 质量作业；边界为“工程结构／构建／缓存／清理／供应链”，不含业务逻辑。
矛盾：        不做的后果：依赖许可证与漏洞无机器判据；缓存无预算、target 失控；标准引用散落
              于任务书与 README，换版无单点；清理与既有旁路备份门禁职责重叠。
正面：        能力：任一依赖变更可在提交前判许可／漏洞／来源；缓存可量测可回收；标准可机读。
              受益者：Rust 工具链维护者、门禁与 CI、后续 007-E 收口。验证：cargo 质量作业＋
              dbtool cache check＋重审四态表。
负面：        资源／维护成本：新增 deny／vet 工具链与配置，需定期更新审计源与 Advisories 快照；
              cargo-vet 首次审计成本高，未覆盖依赖会阻断构建。承担者：007-E-6 任务 A 工作组。
过去依据：    T043—T046 只覆盖体积与 profile，无许可证／漏洞／SBOM／供应链政策；§6.6.3 需单点源。
现在依据：    2026-12-03 实测：rustc 1.100.1、cargo 1.100.1；cargo metadata 78 包，许可证仅
              MIT／Apache-2.0／Unicode-3.0／Unlicense（含组合）；cargo-deny 0.22.2、cargo-audit
              0.23.0、cargo-vet 0.10.3 可取；cache check 实测 target 601.3 MB 超预算（见重审文档）。
              SPDX 3.0.1（2024-12）；SLSA v1.2；OSPS Baseline v2026.08.28。
将来失效条件：上游标准换版（SPDX 4.x、SLSA 2.x、OSPS 新版）；cargo-deny／vet 配置 schema 升级；
              项目转为发布 crate 需 SemVer／许可证对外承诺；CI 平台更换取消 actions/cache。
0 信任校验：  版本号一律实测（rustc／cargo／cargo search），不引记忆；许可证清单由 cargo metadata
              生成，不手抄；cache 数据由 dbtool cache check 输出；未安装工具标注 BLOCKED-TOOL，不虚报。
自由影响：    工具均为本地／CI 开源件，配置随仓库分发；SBOM 走 artifact 不写入版本史；
              缓存与清理可 dry-run，默认不删除。
安全和解：    威胁模型：恶意／被接管依赖、许可证污染、来源替换、构建不可复现。证据：deny 四节、
              vet 审计源、Cargo.lock 与 --locked、SPDX SBOM。代价：维护与首次审计成本。失效条件同上。
复审触发：    任一标准或工具版本变更；新增依赖触碰允许清单外许可证；cargo vet 审计源失效；
              `dbtool gc` 落地改变清理边界。
```

## 3. 理由

- 现有 Rust 工程管理以 `rust/README.md`＋`cache-budget.txt`＋T043—T046 为骨架，缺“依赖政策／供应链审计／SBOM／标准单点声明”，与 §6.6.3 要求的规范—信息两级口径不匹配。本 ADR 把散落判据收敛为“一个标准源＋一份 deny 配置＋一套 vet 骨架”。
- 选择 cargo-deny＋cargo-audit＋cargo-vet 并行而非只留其一：三者判据面不同（政策／漏洞／人工审计），互不替代；vet 挂公开审计源可用较低成本覆盖常见依赖。
- SBOM 选择 SPDX 3.0.1 而非 CycloneDX：项目标准基线以 SPDX 为准；`cargo-sbom` 仅 2.3，故明确其不作主工具，避免“有产物但版本不合规”。

## 4. 替代方案

- **只做 cargo deny，不引 cargo-vet**：成本低，但无人工审计链，无法满足 §6.6.6 已确认决策；不选。
- **只做信息性标准对照，不设硬门禁**：无法在提交前阻断漏洞与许可证污染；不选。
- **SBOM 用 cargo-sbom（SPDX 2.3）**：与 3.0.1 决策冲突；不选。
- **引入 rust-toolchain.toml 钉定**：会改变全体构建面，本批无实测支撑；暂不引入，留待后续 ADR。

## 5. 影响

- **需求／任务**：落 §6.6.3—§6.6.6；任务 A 后续批实现 `dbtool gc` 与 CI 质量作业接线。
- **代码／数据／契约**：新增 `engineering-standards.txt`、`deny.toml`、`supply-chain/`；`rust/.gitignore` 与根 `.gitignore` 补 SBOM 与调试符号排除；不改业务代码。
- **资源／性能／安全**：构建与 CI 增加质量作业耗时；缓存预算以 `cache-budget.txt` 为准；供应链判据前移。
- **文档／迁移**：`rust/README.md` 增补指向（后续批）；`specs/006/S04` 增工程管理维度（后续批）；CI 由任务 B 接线。

## 6. 复审

- 复审日期：2027-03-03。
- 触发条件：标准／工具版本变更；`cargo deny`／`cargo vet` schema 升级；新增依赖越出许可证允许清单；`dbtool gc` 落地。
- 负责人：007-E-6 任务 A 工作组。

## 7. 实施状态（2026-12-03，本批）

| 项 | 状态 | 证据 |
| -- | ---- | ---- |
| 标准单点源 | 已落盘 | `rust/engineering-standards.txt` |
| deny 四节配置 | 已落盘，`cargo deny check` 未跑（工具未装） | `rust/deny.toml`；重审文档 §七 BLOCKED-TOOL |
| cargo-vet 骨架 | 已落盘，`imports.lock` 未生成 | `rust/supply-chain/config.toml`、`audits.toml` |
| SBOM 决策 | 已定 SPDX 3.0.1，工具待选 | 本 ADR §1 决策第 5 条；标准源 `standard.spdx.*` |
| CI 缓存键决策 | 已定，待任务 B 落 workflow | 本 ADR §1 决策第 6 条 |
| `dbtool gc` | 决策已定，实现归后续批 | 本 ADR §1 决策第 7 条；重审文档三域验收 |
| 重审四态表 | 已完成 | `01-项目管理/02-工程决策与技术债/Rust工程管理重审-20261203.md` |

## 8. 将来失效条件

- 项目转为对外发布的 crate，需按 SemVer／许可证对外承诺与发布流程重订本决策；
- SPDX 4.x 或 SLSA 2.x 成为主流且工具链不再支持 3.0.1／v1.2；
- cargo-deny／cargo-vet 被上游弃用或配置格式不兼容；
- CI 平台不再提供 `actions/cache` 或改用其他缓存机制。

## 9. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| deny／vet 工具链安装与首次审计 | 007-E-6 任务 A 工作组 | 下一批 |
| CI 质量作业与缓存接线 | 任务 B 工作组（workflows 唯一写者） | 任务 B 开工 |
| `dbtool gc` 实现与验收 | 007-E-6 任务 A 工作组 | 后续批 |
| 标准换版与差异记录 | 007-E-6 任务 A 工作组 | 版本变更时 |

## 10. 过去依据

- `007-E-并行会话任务书-20261202.md` §6.6（2026-12-03 ykla 令增）与 §6.6.6 已确认决策表。
- `specs/007-project-structure-standardization/tasks.md` T043—T046（构建／缓存／清理／预算，已完成）。
- `工程实践规则.md` §12（清理机制）、§15（禁 unsafe）、§16（并发）。
- `13-软件工程/10-standards-first.md`（标准先行）。

## 11. 现在依据

- 实测工具链：rustc 1.100.1、cargo 1.100.1、rustfmt 1.11.0-stable、clippy 0.1.100（2026-12-03）。
- `cargo metadata --format-version 1 --locked`：78 包，许可证分布见重审文档 §二。
- `dbtool cache check`（2026-12-03 12:2x）：target 601.3 MB（release 395.7、debug 205.6），release 最大二进制 dbtool.exe 3.18 MB。
- `cargo search`（crates.io 直连）：cargo-deny 0.22.2、cargo-audit 0.23.0、cargo-vet 0.10.3、cargo-sbom 0.10.0。

## 12. 0 信任校验

- 版本与许可证不引记忆：全部由命令输出生成；未安装工具标 BLOCKED-TOOL，不写“已通过”。
- `cargo fmt --check` 与 `clippy -D warnings` 当前非全绿（详见重审文档 §四）：本 ADR 不掩盖现状，门禁判据维持，修复归他线／后续批。
- SBOM 与审计结论未生成即不落条目，禁止占位式伪造。

## 13. 自由影响

- 提高：依赖可审计、许可证可判、标准可机读、缓存可预算；离线仍可读全部配置。
- 降低：首次接入成本；cargo-vet 未覆盖依赖可能阻断构建（可用明确豁免解除）。
- 不改变：业务代码、数据库与语料、既有备份策略。

## 14. 安全和解

- 与“不引入 unsafe”和解：本 ADR 不新增源码；工具链属外部依赖，由 audit／deny 报告其风险，不作零承诺。
- 与“不建定时任务”和解：质量作业只在批次与 CI 触发，不设本地定时。
- 与“不伪造结论”和解：audits.toml 与 imports.lock 留空或由工具生成，BLOCKED-TOOL 如实披露。

## 15. 复审触发

- 2027-03-03 定期复审；或标准／工具版本变更、许可证允许清单变更、`dbtool gc` 落地、CI 缓存键调整、cargo deny／vet 配置 schema 升级。
