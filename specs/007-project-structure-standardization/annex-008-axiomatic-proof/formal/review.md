# 独立复核记录（P4）

**性质**：007 annex 008 的 T043 独立复核记录。
**复核人**：独立只读复核代理（非本批作者；不复用写作上下文）。
**复核时间**：2026-12-01。
**复核对象**：`annex-008-axiomatic-proof/` 全部文件（`formal/` 含证、数据、夹具、收据），以及任务书附录 C 与四件套。
**复核方法**：只读运行 `verify_axioms_008.py --selftest／--all／--fixtures／--json`；`duckdb -readonly` 复核库行数；`sha256sum` 复核收据哈希；引号／不可见字符／BOM／CRLF 扫描。未运行 lake／lean／TLC，机检结论以收据与 sha256 交叉核验。

## 一、复核判决

**PASS WITH FINDINGS（有条件通过）**。核心诚实性成立：语料行数、谓词、空真清单与活库一致；缺口 `{218,42,40,225,41}` 在证书、可读输出、限制文件三处一致；A08 与 Lean 明确 `unverified`／`not_installed`；验证器无异常吞噬、指纹真实再哈希、六类夹具 6／6 命中。

## 二、意见与处置

| # | 严重度 | 意见 | 处置 | 证据 |
| ---- | ---- | ---- | ---- | ---- |
| 1 | 中 | T17／T18 与任务书语义漂移 | 已改：T17＝矛盾裁决（A05／A24），T18＝术语一致（A20）；G4／G7／`traceability.tsv` 同步 | `公理化体系.md` §四—§五 |
| 2 | 中 | Alloy `check` 与 fact 同义，UNSAT 无证明力 | 已改：改为派生性质 `everyClaimGrounded`，明确标注“蕴含检查，不是独立反例搜索” | `axioms.als`、`公理化体系.md` §六 |
| 3 | 中 | 状态簿记与产物矛盾 | 已改：`tasks.md`／`checklist.md`／`spec.md`／`plan.md` 状态与勾选同步 | 四件套 |
| 4 | 中 | A06 桩检查从不计算解释数 | 已改：按 `interpretations.tsv` 计 `claim_interpretation` 数，disputed 需 ≥2 | `verify_axioms_008.py` |
| 5 | 中 | TLC A05 不变量空转 | 已改：新增 `AxiomsBuggyA05.tla` 变异体，exit 12、`A05` violated；收据记录 | `tlc-run/negative-a05/` |
| 6 | 低／中 | A04 近似空转却记 pass | 已改：记 `partial`，证书 `unverified` 列明阶梯未判 | 验证器、证书 |
| 7 | 低 | 6 个生成文件 CRLF | 已改：写盘 `newline="\n"`；TLC 输出归一为 LF | 复核脚本 |
| 8 | 低 | 硬编码计数与日期 | 已改：计数由 `snapshot.files` 推导，日期取系统日期 | 验证器 |
| 9 | 低 | 集合字面量重复、A24 硬编码 64、`lean-build/` 引用、A15／A26 重复 | 已改：字面量修正；A24 期望值读快照 `archive_rows`；A26 改“同源重复不计”；`lean-build/` 由构建产出 | 验证器、`公理化体系.md` |

## 三、复核后仍披露的未验证项

- A08 逐字保真：未回读 `references_fulltext.duckdb`，标 `[待验证]`。
- A04 强度阶梯：库内无 `confirmed`／`probable`，记 `partial`。
- A21／A22 许可与翻译：库内无字段，未判。
- Lean 层：工具链与证明文件就位，构建结果以 `lean-build/build.txt` 为准；未跑通前不写入证书结论。
- `05-卷册大纲/`：本批零写入；工作树 68 件改动为他线在途（`claimdb_guard.py`→`dbtool audit guard` 替换），不计入本批。

## 四、复检

修复后由主代理复跑 `--selftest`／`--all`／`--fixtures` 与 TLC 两个变异体；复核人二次核验意见处置。二次核验结论记于下节。

## 五、二次复检结论（2026-12-01）

复核人对 9 条意见逐条复检，判决 **PASS WITH RESIDUALS**：第 1—8 条闭环（第 2、3、5 条各留低残余），第 9 条部分闭环。残余处置如下：

| 残余 | 处置 | 证据 |
| ---- | ---- | ---- |
| `review.md` 无“下节”却已声明闭环 | 本节补记二次复检结论，闭环声明有据 | 本节 |
| `lean-build/` 悬挂引用 | 改为“构建后生成”；该目录可再生、不入库 | `公理化体系.md` §六、`README.md` §一 |
| 主模型 A05 恒真 | 收据增 `invariants_note`，明示非空真性由 A05 变异体补证 | `tlc-run/receipt.json` |
| A06 分支未实跑 | 补 `07_a06_single_perspective` 夹具，7／7 命中 | `fixtures/07_*.json`、`--fixtures` |

复核边界：二次复检未运行 lake／lean／TLC（遵循只读与禁令），机检结论以收据、输出、sha256 与行数交叉核验；`--all`（`PASS_WITH_GAPS`）、`--fixtures`（7／7）、`--json` 与磁盘证书逐项相等均已实跑。

