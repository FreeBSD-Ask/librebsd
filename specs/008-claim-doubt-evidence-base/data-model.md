# 数据模型：008 九张契约表（v3.0）

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，落实 FR-011 与 S-01；字段级定义与契约登记。**状态：v3.0 草案，随 spec 1.5.0 生效**。
**落点**：优先建于 `historical_claims.duckdb` 内（同库事务便于回退）；若独立建库，须登记 `folder_db_registry.csv` 与 `schema_meta`（T106 决策）。
**命名**：分组输出表加后缀 `_g{N}`（N＝2—7），结构与主表一致；合并时去后缀入主表。

## 一、契约登记

| 表 | 级别 | 版本列 | 写者 | 合并键 | 说明 |
| -- | ---- | ------ | ---- | ------ | ---- |
| `target_set` | 核心 | `target_set_ver` | 008-1 | `target_uid` | 目标集快照 |
| `target_identity` | 冻结 | `identity_ver` | 008-1 | `target_uid` | 稳定身份层 |
| `criteria_dict` | 冻结 | `criteria_ver` | 008-1 | `criteria_ver` | 判据字典 |
| `slot_assignment` | 核心 | `criteria_ver`／`target_set_ver` | 008-2—008-7 | `claim_id` | 落位判定 |
| `source_reconciliation` | 核心 | `criteria_ver` | 008-2—008-7 | `claim_id`＋`evidence_id` | 原始库对账 |
| `doubt_claim_link` | 核心 | `link_ver` | 008-2—008-7 | `doubt_id`＋`claim_id` | 双库互指 |
| `doubt_review_008` | 核心 | `criteria_ver` | 008-2—008-7 | `doubt_id` | 释疑四态 |
| `quarantine_claim_008` | 核心 | `batch` | 008-2—008-7 | `claim_id` | 不合格归档 |
| `fill_link` | 冻结 | `link_ver` | 008-2—008-7 | `claim_id` | 可追溯链接 |

## 二、`target_set`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `target_uid` | VARCHAR | 是 | 主键，不可变 | 稳定身份键 |
| `target_id` | VARCHAR | 是 | 唯一，显示码 | 卷.章.节.小节，可随改号变 |
| `level` | VARCHAR | 是 | vol／ch／sec／subsec | 层级 |
| `parent_uid` | VARCHAR | 是 | 外键→`target_uid`；vol 为空串 | 父节点 |
| `title` | VARCHAR | 是 | 非空 | 当前题名快照 |
| `path` | VARCHAR | 是 | 非空 | 当前路径快照 |
| `topic_tag` | VARCHAR | 是 | BSD／LINUX_ANCHOR／COMPARE／OTHER | 主题标签 |
| `status` | VARCHAR | 是 | active／retired | 目标状态 |
| `target_set_ver` | VARCHAR | 是 | 与 `criteria_dict` 绑定 | 目标集版本 |
| `extracted_at` | TIMESTAMP | 是 | ISO 8601 | 抽取时点 |

**索引**：`(level, parent_uid)`、`(topic_tag)`、`(status)`。

## 三、`target_identity`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `target_uid` | VARCHAR | 是 | 主键，不可变 | 同 `target_set` |
| `parent_uid` | VARCHAR | 是 | 自引用 | 层级 |
| `path` | VARCHAR | 是 | 当前唯一 | 可变 |
| `title` | VARCHAR | 是 | 非空 | 可变 |
| `title_version` | INTEGER | 是 | ≥1 | 题名版本号 |
| `identity_ver` | VARCHAR | 是 | 非空 | 身份层版本 |
| `updated_at` | TIMESTAMP | 是 | ISO 8601 | 更新时点 |

**别名**：单独表 `target_alias(old_path PK, target_uid FK, since, reason)`；`old_path` 唯一且不等于现路径。

**一致性**：同版本 `target_set` 与 `target_identity` 行集一一对应（行数差 0、uid 集相等），由 `audit_target_identity` 校验；两表分工为“版本快照／稳定键表”，不合并。

## 四、`criteria_dict`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `criteria_ver` | VARCHAR | 是 | 主键 | 判据版本 |
| `dim` | VARCHAR | 是 | T／E／A／F／P／L | 维度 |
| `threshold` | INTEGER | 是 | 0—5 | 阈值 |
| `weight` | DECIMAL(4,2) | 是 | 合计 1.00 | 权重 |
| `rule` | VARCHAR | 是 | 非空 | 判定规则 |
| `anchor_ref` | VARCHAR | 是 | `quality-rubric.md` 锚点节 | 锚点引用 |
| `effective_from` | TIMESTAMP | 是 | ISO 8601 | 生效时点 |
| `superseded_by` | VARCHAR | 否 | 外键→`criteria_ver` | 被取代版本 |

## 五、`slot_assignment`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `claim_id` | VARCHAR | 是 | 主键之一 | 外键→`claim` |
| `target_uid` | VARCHAR | 是 | 主键之一 | 外键→`target_identity` |
| `match_score` | DECIMAL(5,4) | 是 | 0—1 | 匹配分 |
| `t,e,a,f,p,l` | INTEGER | 是 | 0—5 | 六维分 |
| `verdict` | VARCHAR | 是 | 五态枚举 | 判定 |
| `reason_code` | VARCHAR | 否 | 枚举见 rubric §四 | 补全／更正理由 |
| `criteria_ver` | VARCHAR | 是 | 外键→`criteria_dict` | 判据版本 |
| `target_set_ver` | VARCHAR | 是 | 非空 | 目标集版本 |
| `judge_ver` | VARCHAR | 是 | 非空 | 判定器版本 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `reviewer_a` | VARCHAR | 是 | 非空 | 评审 A |
| `reviewer_b` | VARCHAR | 是 | 非空 | 评审 B |
| `adjudicator` | VARCHAR | 否 | 分歧时必填 | 裁决人 |
| `judged_at` | TIMESTAMP | 是 | ISO 8601 | 判定时点 |

**主键**：`(claim_id, target_uid, batch)`；**索引**：`(verdict)`、`(batch)`、`(target_uid)`。
**约束**：五态计数＝总数；`verdict=QUALIFIED` 时 `t≥4 ∧ e≥4 ∧ a≥4 ∧ f≥4 ∧ p≥4 ∧ l=5 ∧ Q20≥80`。

## 六、`source_reconciliation`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `claim_id` | VARCHAR | 是 | 主键之一 | 外键→`claim` |
| `evidence_id` | VARCHAR | 是 | 主键之一 | 外键→`evidence` |
| `source_id` | VARCHAR | 是 | 外键→`raw_source` | 源 |
| `locator_kind` | VARCHAR | 是 | db_text／db_fulltext／catalog_only／external_pending | 定位器类型 |
| `quote_hash` | VARCHAR | 否 | 64 hex | 引文级哈希（规范化后） |
| `source_hash` | VARCHAR | 否 | 64 hex | 源级哈希 |
| `hash_match` | BOOLEAN | 否 | 三值：真／假／NULL | NULL＝不可哈希 |
| `diff_class` | VARCHAR | 是 | 缺失／哈希不符／定位器缺口／版本漂移／引文异常 | 差异分类 |
| `quote_len` | INTEGER | 是 | ≥0 | 引文长度 |
| `criteria_ver` | VARCHAR | 是 | 非空 | 判据版本 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `checked_at` | TIMESTAMP | 是 | ISO 8601 | 对账时点 |

**主键**：`(claim_id, evidence_id)`；**索引**：`(diff_class)`、`(hash_match)`、`(batch)`。
**算法**：按 `(source_db, source_table, local_pk, text_column)` 重取原文 → NFC／空白规范化 → 子串定位 → 计算引文哈希；`catalog_only`／`external_pending` 归定位器缺口，不判哈希不符。

## 七、`doubt_claim_link`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `doubt_id` | VARCHAR | 是 | 主键之一 | 外键→`doubts_to_resolve` |
| `claim_id` | VARCHAR | 是 | 主键之一 | 外键→`claim` |
| `link_basis` | VARCHAR | 是 | claim_id／dual_marker_id／keyword_time | 链接依据 |
| `confidence` | DECIMAL(4,3) | 是 | 0—1 | 置信度 |
| `link_ver` | VARCHAR | 是 | 非空 | 链接版本 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `linked_at` | TIMESTAMP | 是 | ISO 8601 | 链接时点 |

**主键**：`(doubt_id, claim_id, link_basis)`；**索引**：`(claim_id)`、`(doubt_id)`。

## 八、`doubt_review_008`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `doubt_id` | VARCHAR | 是 | 主键 | 外键→`doubts_to_resolve` |
| `verdict` | VARCHAR | 是 | 保留／落位／关闭／不合格 | 四态 |
| `target_uid` | VARCHAR | 否 | 落位时必填 | 目标 |
| `basis` | VARCHAR | 是 | 非空 | 判定依据 |
| `criteria_ver` | VARCHAR | 是 | 非空 | 判据版本 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `reviewed_at` | TIMESTAMP | 是 | ISO 8601 | 复核时点 |

**索引**：`(verdict)`、`(batch)`。

## 九、`quarantine_claim_008`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `claim_id` | VARCHAR | 是 | 主键 | 原 claim |
| `row_snapshot` | BLOB／VARCHAR | 是 | 原行 JSON | 快照 |
| `reason` | VARCHAR | 是 | 非空 | 理由 |
| `reason_code` | VARCHAR | 是 | 枚举 | 分类 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `backup_ref` | VARCHAR | 是 | 备份槽路径 | 可还原 |
| `quarantined_at` | TIMESTAMP | 是 | ISO 8601 | 归档时点 |

**索引**：`(reason_code)`、`(batch)`。

## 十、`fill_link`

| 列 | 类型 | 必填 | 约束 | 说明 |
| -- | ---- | ---- | ---- | ---- |
| `claim_id` | VARCHAR | 是 | **唯一** | 每条 claim 至多一条 |
| `target_uid` | VARCHAR | 是 | 外键→`target_identity` | 目标 |
| `block_no` | INTEGER | 是 | 1—12 | 小节内块号 |
| `filled` | BOOLEAN | 是 | 与真实链接互推 | 无幽灵／无漏登 |
| `link_ver` | VARCHAR | 是 | 非空 | 链接版本 |
| `batch` | VARCHAR | 是 | 非空 | 批号 |
| `audit_stamp` | VARCHAR | 是 | 非空 | 审计戳 |

**主键**：`claim_id`；**唯一**：`(target_uid, block_no)`；**索引**：`(target_uid)`。
**约束**：`block_no ≤ 12`；同 `contentHash` 至多一条；`REJECTED`／`UNDECIDED` 零入纲。

## 十一、变更与门禁

- 改本文件或任一表结构：走 ADR＋`dbtool audit guard`＋`audit_databases.py`；契约版本入登记表。
- 合并：各组 `*_g{N}` 按合并键全序并入；合并前校验 schema 版本、行数守恒、主键唯一、无孤儿；合并后跑 `claimaudit verify-links` 与 `audit_target_identity`。
- 回退：组库整库回退；主库合并前备份 `12-数据库备份/` 专项槽。
