# ADR-0033：记忆库轮替机检固化为 dbtool audit-memory（2026-12-19）

- **状态**：已接受（2026-12-19，ykla 四项裁决之第 4 项）
- **日期**：2026-12-19
- **裁决人**：ykla
- **执行者**：主代理
- **复审日期**：2027-03-19
- **替代关系**：不替代任何 ADR；承接第十六轮轮替机检 `script/_mem_rotate16_check.sh`（临时件）。

## 1. 形式

- **决策**：新增 dbtool 子命令 `audit-memory`（纯 std，零新依赖；anyhow／regex／serde_json 已在依赖表），判据 A—L（索引↔磁盘双向差集、`name`＝文件名、frontmatter 合规与 description 折行、description 超长 WARN、`[[wiki]]` 死链、直角引号、CRLF、BOM、U+FFFD、热卡清单、索引预算、`retired` 标记越界），含 `--selftest` 正负夹具与模块单测。

## 2. 矛盾

不固化：机检为每轮临时件，判据口径靠总录卡文字维护，换会话即重写，存在口径漂移与判据空转风险；bash 与 `cut -c`／`grep -c $'\r'` 等 MSYS 陷阱还会造成假红（第十六轮实测）。固化为 Rust：多一个子命令与工具表行，且记忆库在仓库外、不能进 CI 门禁矩阵，收益集中在“可复跑、可注册、可自证”。

## 3. 正面

- 判据口径集中在一处，轮替与收口可一键复跑；`--selftest` 自证判据非空转。
- 与全库 Rust 化方向一致；工具表与 README 登记后满足固定脚本可引用要求。
- 判据含“索引预算”（200 行／25 KiB，依据 Claude Code 官方 memory 文档）与“retired 标记越界”，与生成式索引期的写法约束同口径。

## 4. 负面

- 多一处源码需维护（约 700 行）与 README 行增补。
- S09 工具总表（`工具总表.tsv`，54 件）只扫描 `01-规则/脚本与命令/` 目录，Rust 子命令不产生独立行；登记落点为 `脚本与命令/README.md` 行＋ADR＋本模块 `--selftest`，工具表仅随 README 引用覆盖率重生成。
- 记忆库在仓库外，CI 仍不覆盖本工具；门禁面（第四十八件）只覆盖脚本引用登记。

## 5. 验收

| 判据 | 结果 |
| ---- | ---- |
| `cargo fmt --all -- --check` | PASS（`cargo fmt --all` 后零 diff） |
| `cargo clippy -p dbtool --all-targets -- -D warnings` | PASS |
| `cargo test --release -p dbtool` | PASS（163 passed；含 `audit_memory` 单测 3 例与注册表自检） |
| `dbtool audit-memory --selftest` | PASS（16/16：A／B／C／D／E×3／F／G／H／I／J×2／K／L×2；D／K 断言 WARN 实发条数，I／J 断言 INFO 出现与不出现，非仅“未升级 FAIL”） |
| 对现记忆库实跑与 bash 基线归一比对 | PASS：59 卡，0 FAIL／5 WARN（description 超长，与 bash 同 5 件）／41 INFO；差异仅两处属设计内——Rust 剔除行内代码内示例 `[[...]]`，且链接字符集不含 `*`／`:`（bash 未剔码故多报，与 bash 脚本自注“反引号内示例文本除外”一致） |
| 自动探测 | PASS：按仓库 slug 命中 `librebsd-576307343f2ce42c/memory`，归档层自动取同级 `memory-archived-20261022` |
| `dbtool audit-task-lifecycle` 对 `mem-rot-check-20261219` | PASS（0 FAIL；该行“声明 2 轮、实有 0 轮”属在途 WARN，收口时回填） |
| `dbtool audit-rust-unsafe`／`dbtool audit-tool-registry`／`dbtool audit-engineering-practice` | PASS |
| 常备六件（sync-baseline／longline-status／audit-gate-registry／audit-sidecar-backup／audit-rule-dup／audit-spec-pairing） | PASS |

## 6. 回退

`git revert` 本批提交（模块＋三处接线＋工具表行＋README 行＋ADR）；bash 机检脚本仍可复用；不涉数据与库。

## 7. 0 信任校验

- 判据逐条来自第十六轮总录卡“现行口径”与 bash 基线脚本，实测读数对现记忆库逐项比对。
- 索引预算常数注明外部依据（Claude Code 官方 memory 文档：前 200 行或 25 KiB），不凭记忆。
- 验收不预填：§5 各格在实跑后回填退出码与回读路径。

## 8. 将来失效条件

1. 记忆库布局再变（目录名、归档层命名、frontmatter 版式）；
2. 宿主对 `MEMORY.md` 的载入预算变更（现行参照为 200 行／25 KiB）。

## 9. 承担者

主代理（各轮记忆轮替会话）。

## 10. 复审触发

2027-03-19 或记忆库布局变更，二者先到者为准。

## 11. 自由影响

无面向用户的自由裁量面；工具仅只读检查，`--selftest` 用临时目录并在退出时删除。

## 12. 安全和解

只读工具，零写入面；检查失败一律退出码 1 并给可定位的文件与行号；不自动修复（修复动作仍由轮替会话人工执行，保持“删除型修复的正向收紧优先”纪律）。

## 13. 过去／现在／将来依据

- **过去依据**：bash 机检脚本（`script/_mem_rotate16_check.sh`，第十六轮）；本 ADR 落定前各轮靠总录卡文字维护口径。
- **现在依据**：Rust 子命令 `dbtool audit-memory`（本 ADR §1），判据 A—L 与 `--selftest` 13 例；对现记忆库实跑 0 FAIL。
- **将来依据**：布局或载入预算变更时按 §8 重估判据与常数。
