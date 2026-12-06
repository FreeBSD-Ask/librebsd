# T303 reconcile 引擎 v1（原件哈希对账）与 008-2 首轮

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，记录 `claimaudit reconcile` 实现口径与 008-2 卷域首轮。**日期**：2026-12-07。
**口径来源**：`quality-rubric.md` v2.1 §三 E／P 锚点；`source_reconciliation` schema（`historical_claims_audit.duckdb`）；T303“claim→evidence→raw_source→本地原件行”。

## 一、引擎口径（`claimaudit-0.3.0-recon-v1`）

- **对账面**：本组 `slot_assignment_g{N}` 的全部 claim→evidence→raw_source 链接（1 对多全取）。
- **原件定位**：`raw_source.local_path`（本地 DuckDB）＋`source_table`＋`text_column`＋`local_pk`；主键列由 `duckdb_constraints()` 的 PRIMARY KEY 解析，缺省回退 `id`。
- **哈希口径**：`raw_source.text_hash` 为原件 `text_column` 的 SHA-256（实测 `sha256(body)==text_hash`）；`quote_hash=sha256(quote)`；`source_hash=sha256(原件文本)`。
- **判类**：
  | 类 | 判据 |
  | -- | ---- |
  | `MISSING` | 无原件行（local_path 缺失／主键未命中） |
  | `HASH_MISMATCH` | `sha256(原件文本) ≠ raw_source.text_hash`（原件已变） |
  | `QUOTE_ANOMALY` | 哈希一致但 `position(quote IN 原件文本)=0`（引文不逐字在正文列） |
  | `LOCATOR_GAP` | `catalog_only`／`db_fulltext`／表名不可解析／无 raw_source |
- **clean 不落表**：依 008-9／008-10 先例，`source_reconciliation_g{N}` 只存差异行（主表 `diff_class` 无 MATCH 值）；clean 仅计数入报表。
- **引文不出 DuckDB**：旧邮件正文可能含非 UTF-8 字节，JSON→String 会以 U+FFFD 替换造成**假 QUOTE_ANOMALY**（实测未修前 2 861，修后 80）。`ri` 临时表由 `INSERT ... SELECT` 直接自 claim 库构建，引文始终留在 DuckDB 内。
- **E 回填与五态重导**：`MISSING→E=1`、`HASH_MISMATCH→E≤2`、`QUOTE_ANOMALY→E≤3`；`LOCATOR_GAP` 不动 E（归 P）。回填后按 `quality-rubric` 守序链**重导** `verdict`／`reason_code`，保证 E 与五态一致（Check 306）。

## 二、008-2 首轮结果（batch `008-2-recon-b001`）

- 链接 12 242 条（12 237 claim，5 条双链）。
- 对账：**clean 11 431（93.4%）**／`HASH_MISMATCH` 137／`QUOTE_ANOMALY` 80／`LOCATOR_GAP` 594／`MISSING` 0。
- `LOCATOR_GAP` 细分：`catalog_only` 325／`db_fulltext` 178／表名不可解析 83／无 raw_source 8。
- 差异行 811 写入 `source_reconciliation_g2`；E 回填涉及 claim **217** 条，五态按新 E 重导：
  `NEEDS_COMPLETION` 6 300→**6 163**、`NEEDS_EVIDENCE` 358→**495**、`UNDECIDED` 5 578、`QUALIFIED` 1（合计 12 237 不变）。E-五态一致性复核 **0 条不一致**；`source_reconciliation_g2` 811 行主键唯一、无悬空 target。
- 抽样直测：`QUOTE_ANOMALY` 样本（tech-kern `CL-RM-265920`）引文实为邮件 **subject**、正文仅 `\r\n`，属真异常；`HASH_MISMATCH` 样本（freebsd-emulation 三条）原件 `sha256(body)` 与记录 `text_hash` 全不同，属原件变更。

## 三、口径说明

- `HASH_MISMATCH` 137 条是**原件与采集时哈希不一致**，可能是原件修订／重采集，须在 T305 P1 复核；不直接判伪。
- `QUOTE_ANOMALY` 80 条多为引文取自 subject／不同列或截断片段，须 T305 改锚或改引文。
- `LOCATOR_GAP` 594 条属定位器缺口（非卷路径），不降 E；由 T304／T305 补定位器。
- 本引擎为**机判对账**，差异裁定仍须人工复核（T305／T316）；`source_reconciliation_g2` 不写主库，008-12 统一合并。

## 四、复现命令

```text
cargo build --release -p claimaudit
./00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/claimaudit.exe \
  --root . reconcile --group 2            # dry-run：打印对账汇总
./…/claimaudit.exe --root . reconcile --group 2 --apply   # 写 source_reconciliation_g2＋E 回填
```

- 幂等：`INSERT OR REPLACE` 以 `(claim_id, evidence_id)` 为主键；E 回填取 `least`，可重复执行。
- 写库门禁：`dbtool audit guard-path --db <g2 库>`；主库与 claim 库全程只读。
