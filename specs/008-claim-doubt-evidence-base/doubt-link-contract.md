# T126 双库互指契约与 outline_path 归一规则（v0）

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，落实 FR-006（T126，008-1 Wave 0）。**008-1 定稿**，供 008-2—008-11 各组按契约写本组输出库。

## 一、`doubt_claim_link` 表契约（已建，落 `historical_claims_audit.duckdb`）

| 列 | 类型 | 约束 | 说明 |
| -- | ---- | ---- | ---- |
| `doubt_id` | VARCHAR | 主键之一 | 逻辑外键→`doubts_standalone.doubts_to_resolve`（跨库不建物理 FK） |
| `claim_id` | VARCHAR | 主键之一 | 逻辑外键→`historical_claims.claim` |
| `link_basis` | VARCHAR | 主键之一，∈claim_id／dual_marker_id／keyword_time | 链接依据 |
| `confidence` | DECIMAL(4,3) | 0—1 | 置信度 |
| `link_ver` | VARCHAR | 非空 | 链接版本 |
| `batch` | VARCHAR | 非空 | 批号 |
| `linked_at` | TIMESTAMP | 非空 | 链接时点 |

**主键** `(doubt_id, claim_id, link_basis)`；**索引** `claim_id`、`doubt_id`。分组写 `doubt_claim_link_g{N}`，008-12 按主键全序并入主表。

## 二、`outline_path` 归一规则

释疑库 `doubts_to_resolve.outline_path` 含三类失真路径，一律归一到 75 卷 `target_uid`（卷级）：

| 失真类 | 样本／量级 | 归一规则 |
| ------ | ---------- | -------- |
| 非卷路径 | `shenyue/jianyi_by_volume2`（569） | 视同无卷归属，按疑点 `keyword` 与卷主题关键词匹配归卷；无命中入 `UNDECIDED` 候选 |
| 增补对照表路径 | `全量证据复核增补对照表-2026-10-14.md`（465） | 同上，非卷路径不入卷 |
| 旧卷路径 | `05-卷册大纲/第11卷-...`（303，旧 24 卷口径） | 按旧卷号经 T304 映射或卷主题归新卷；无法判者单列 `unresolved`，不猜测填充 |

- 归一结果写 `doubt_review_008.target_uid`（卷域组 T302 执行）。
- 归一不得以题名或路径作键；一律键于不可变 `target_uid`（FR-022）。
- 全部归一／未归一逐条留痕，禁静默丢弃。

## 三、写入与门禁

- 各组只写 `doubt_claim_link_g{N}` 与本卷独有疑点；合并者单写主表。
- 写后跑 `claimaudit verify`（`fill_dangling` 校验）与 `audit_target_identity`。
- `link_basis`／`confidence` 缺项、孤儿、双向不一致均判 FAIL。