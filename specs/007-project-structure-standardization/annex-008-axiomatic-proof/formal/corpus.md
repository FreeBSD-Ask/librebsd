# 声明语料域与映射约定（P3）

**性质**：007 annex 008 的 P3 历史对象域声明；对应 T030—T034。
**作用**：把 `historical_claims.duckdb` 与 `doubts_standalone.duckdb` 的一批真实记录固定为**声明语料域**，供 Python 验证器做相对一致、相对完备与闭包检查。
**自反性声明**：本语料域是对历史编纂数据库某一批次的切片式重构，不等于 BSD 历史实在，也不声称覆盖全部史料。
**只读**：抽取过程只读打开数据库，不写库、不建表、不改索引。

## 一、语料域定义

| 域 | 载体 | 谓词 | 行数（2026-12-01 实测） |
| ---- | ---- | ---- | ---- |
| C1 claim | `historical_claims.claim` | `substr(created_at,1,10) = '2026-11-20'` | 240 |
| C2 evidence | `claim_evidence` ⋈ `evidence` | 属 C1 claim 的证据链接 | 242 |
| C3 source | `raw_source` | C2 引用到的 source | 79 |
| C4 section | `source_chapter` | C3 的旧卷章映射（`link_type` 原样保留） | 9 |
| C5 period | `historical_period` | 全表（6 期，含显式交叠声明） | 6 |
| C6 doubt | `doubts_to_resolve` ＋ `doubts_archive_20260924` | 全表（现行 2 995 ＋ 归档 64） | 3 059 |
| C7 review | `doubt_review_log` | 全表 | 4 290 |
| C8 interpretation | `claim`／`controversy` | C1 内 `claim_type <> 'FACT'`；`controversy` 全表 | 1 ＋ 11 |

**为什么按创建日切片**：`claim` 共 49.8 万行，`evidence` 52.4 万行，全量抽取无法作为可提交快照。`2026-11-20` 是单批次日，行数适中，且 C1→C2→C3 闭包完整（无跨日引用缺口），可作为相对完备的声明对象域。选择谓词是**声明**而非“全部历史”；扩域须重证（A29）。

**C4 粒度为章**：`source_chapter.sec` 在该批记录中为空串，故叙事单元落到 `vol-ch`；不臆造节级坐标。

## 二、映射约定

- **状态**：库内 `claim.status` 只有 `supported`／`rejected`；形式层分别映射为 `supported`／`refuted`。库内不存在 `confirmed`／`probable`／`disputed`，故 A04 的“confirmed 需 ≥2 独立来源”在本语料域内**空真**，验证器只检查 `supported ⇒ 有支持证据`、`refuted ⇒ 有反证`。空真项在证书中记 `vacuous`，不记 `pass`。
- **等级**：`evidence_level` 取库内约定 `L1`（仅相关性，最弱）→ `L5`（直接来源，最强），见 `schema_meta_legacy.evidence_level_convention`；两套编码方向相反，不与 `source_layer` 互算。
- **独立性**：`source_independence` 记录同一 claim 内两源的关系；本语料域 79 源全部为单源 claim，独立对数为 0，A15／A26 空真。
- **叙事强度**（A25 的可操作化，本体系自定并披露）：`rank(FACT)=1`、`rank(INTERPRETATION|CAUSAL_CLAIM)=2`、`rank(CONTROVERSY)=3`；证据强度 `1 + min(独立源数, 2)`。判据为 `rank ≤ 证据强度`。该量表是建模选择，不主张历史解释有客观等级；写入 `limitations.md`。
- **存疑依据**（A17）：`resolved ⇒ resolution_summary` 非空为硬判据；`resolution_evidence` 非空为**依据**判据，缺失的行登记为已披露缺口（A18），不静默放过。
- **引文保真**（A08）：本语料域只验证引文可解析（anchor 与 quote 非空、source 在 C3 内、quote 有 sha256）；逐字保真需回读 `references_fulltext.duckdb` 原文，本批标 `[待验证]`，不写进证书结论。

## 三、生成与复核

- 抽取器：`formal/extract_corpus.py`（只读；输出 `formal/data/*.tsv` 与 `formal/data/snapshot.json`）。
- 验证器：`formal/verify_axioms_008.py --all`（读 TSV，不连库）。
- 快照指纹：`snapshot.json` 记录每个 TSV 的 sha256 与库文件 sha256；证书绑定该指纹（A30）。
- 复跑：`python formal/extract_corpus.py && python formal/verify_axioms_008.py --all`；对象变更后指纹不同即证书过期。
- 归档保留：`doubts_archive_20260924` 的 64 行作为“存疑不删除”的保留证据，验证器检查其仍在归档表内。

## 四、覆盖与空真清单（2026-12-01）

| 公理／定理 | 状态 | 说明 |
| ---- | ---- | ---- |
| A01／T8／D4 | 可判 | 79 源逐条查 provenance |
| A03／T1 | 可判 | 240 claim 逐条查支持证据 |
| A05／A24／T4／T17 | 空真 | 语料域内无 `contradicts` 链接 |
| A06／T11 | 空真 | 无 `disputed` claim |
| A07／T3／D5 | 可判（解析层） | 242 引文逐条查 source／anchor／quote |
| A08／T14 | `[待验证]` | 需回读原文，未在本批运行 |
| A09／A10／T6／D7 | 可判 | 9 个叙事单元；未映射 claim 记缺口 |
| A11／T5 | 可判 | 6 期序与交叠声明 |
| A12／T12 | 部分 | 仅 17 条有 `event_date`，其余为空 |
| A16 | 部分 | 198／240 有 `reviewed_by`，42 条登记缺口 |
| A17／T17／T18 | 可判 | 2 995 现行 ＋ 64 归档存疑 |
| A23／T16 | 空真 | 语料域内无 `parent_claim_id` |
| A25 | 可判（自定量表） | 见上 |
| A27／T7 | 已机检 | TLC 18 496 状态 0 违反；跳级变异体被捕获；审阅日志另有 41 行缺 id（缺口登记） |
| A30／T20 | 可判 | 证书指纹复算 |
