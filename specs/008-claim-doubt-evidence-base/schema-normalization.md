# T127 两库口径归一登记（v0）

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，落实 FR-009（T127，008-1 Wave 0）。**008-1 定稿**；实际改两库 schema 须走 ADR 与写库门禁，本文件登记口径与本批已核状态。

## 一、`schema_meta`

- 两库（`historical_claims`、`doubts_standalone`）与独立库 `historical_claims_audit` 采用同一 10 列结构：`schema_name／schema_version／built_at／source_snapshot／generator／git_commit／row_count／checksum／quality_profile／notes`。
- 存储格式：均已 v2.0.0（DuckDB 2.0.1 引擎；以 `SELECT tags FROM duckdb_databases()` 读存储版本，禁读文件头）。
- 独立库 `schema_meta` 已登记 `historical_claims_audit`／`1.0.0`／起源 `script/008_build_audit_db.sql`，notes 记跨库逻辑外键与 T106 独立库落点。

## 二、字段与枚举口径

- **证据等级 L1—L5**：沿用 `claim.evidence_level` 现有分布（L4 多／L3 次；L1 5 853／L2 3 747／L5 225）。定义以 `quality-rubric.md` §三 E 维锚点为准；不改现有值。
- **`claim_type` 枚举（8 类）**：`FACT`／`INTERPRETATION`／`COMPARISON`／`ORIGIN_CLAIM`／`CONTROVERSY`／`CAUSAL_CLAIM`／`FIRST_APPEARANCE`／`MOTIVATION`。现行分布 FACT 496 843（99.68%）为主；枚举冻结，不新增。
- **命名**：表名／列名一律 `snake_case`，语义直观；新表须两处登记（`folder_db_registry.csv`＋`schema_meta`）。

## 三、变更与门禁

- 改任一表结构：走 ADR＋`dbtool audit guard --db <库>`＋`audit_databases.py`。
- 本批不实际改两库 schema（只登记口径）；`claim_type`／`evidence_level` 现有值不作改写，避免损原文（NFR-003）。
- 各组写本组输出库时，schema 版本列（`criteria_ver`／`target_set_ver`）须与独立库一致。