# T301 judge 引擎 v1（六维五态机器预核）与 008-2 首轮

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，记录 `claimaudit judge` 子命令的实现口径与 008-2 卷域首轮结果。**日期**：2026-12-06。
**前置裁定**：ykla 2026-12-06 三决策——①先补 judge 引擎再精判；②合格线＝claim 须自带完整五字段（U-02）；③授权走门禁写本组输出库。

## 一、引擎口径（judge_ver＝`claimaudit-0.3.0-judge-v1`）

- **候选集**（卷为不可分单元，本组只判本组卷）：①v0 已归卷 `NEEDS_COMPLETION` 且卷属本组；②v0 候选池 `UNDECIDED` 且文本命中本组卷强特征词（权重 ≥0.60）。未命中本组卷者不写行，留待归属组。
- **定卷**：已归卷沿用 v0 卷；候选池按 `卷域划分.tsv` 本组卷的强特征词加权取最高。
- **六维**（整数 1—5，`quality-rubric.md` §三）：
  - T：专名级特征词（≥0.80）命中 5；权重 ≥0.60 为 4；≥0.45 为 3；否则 2。
  - E：`claim_evidence.strength`（decisive／direct 5、strong 4、moderate／contextual 3、weak 2）与 `evidence_level` 等级上限（L1 5／L2—L4 4／L5 3）取小；无引文封顶 3。
  - A：以既有复核状态为代理——`supported` 且无争议标记 4；`rejected` 2；其余 3（机器不能判真伪，故只作预核）。
  - F：五字段齐备（要点文本≥20 字／史料引文／年代语境／辨析体裁或争议标记／文献著录或锚）记 4；四字段 3；三字段 2；其余 1。**U-02：F≥4 仅当五字段齐备**，缺字段落补全队列。
  - P：`source_db`＋`local_pk`＋`text_hash`＋`first_hand` 四层闭合 5；三层 4；有定位键 3；仅证据 2；无 1。
  - L：claim 术语与子节标题术语重合计分。唯一最优且 ≥2 分 → 5（`target_uid` 落该子节 `SS-*`）；唯一且 1 分 → 4；2—3 个并列 → 3；其余 4。
- **五态守序链**（`quality-rubric.md` §四）：`REJECTED`（T<3 ∨ L<3 ∨ A<2）＞`QUALIFIED`（Q20≥80 ∧ T／E／A／F／P≥4 ∧ L=5）＞`NEEDS_EVIDENCE`（T≥4 ∧ L≥4 ∧ (E<4 ∨ P<4)）＞`UNDECIDED`（L=3）＞`NEEDS_COMPLETION`（残量）。
- **评审署名**：`reviewer_a=claimaudit-judge-v1`，`reviewer_b=machine-pending-human`，`adjudicator=NULL`。**机判不得冒充人工双盲签署**（FR-017／NFR-011）；人工复核完成后另批覆盖。

## 二、008-2 首轮结果（batch `008-2-b001`）

- 卷域：15／18／27／28／29／31／63（7 卷，1 900 子节）。
- 候选：62 579（含本组卷强特征词的全部 `UNDECIDED`）；达路由阈值并判定 **12 237**。
  - 来源：v0 已归卷 8 201（V-018 Linux 8 175／V-063 26）；候选池命中 4 036。
  - 覆盖：本组 8 201 条 `NEEDS_COMPLETION` **零遗漏**；未达阈值候选不写行、不越组。
- 五态：`NEEDS_COMPLETION` 6 300／`UNDECIDED` 5 578／`NEEDS_EVIDENCE` 358／`QUALIFIED` 1；`REJECTED` 0。
- 落卷：V-018 11 279／V-028 748／V-015 184／V-063 26；其中 1 210 条 L=5 直接落子节 `SS-*`（V-18 1 101／V-28 75／V-63 19／V-15 15）。
- 输出库：`04-现代研究文献/historical_claims_audit_g2.duckdb`，表 `slot_assignment_g2`（结构与主表一致，表名去后缀即可并入主表）。`dbtool audit guard-path` PASS；dry-run 复算五态计数与库内逐项一致。

## 三、口径说明与限制

- **机器预核而非终判**：T／A 为关键词与既有状态代理，不是人工史实判定；`QUALIFIED` 仅 1 条符合“五字段齐备＋唯一子节＋全维达标”的极严条件，属预期（claim 多为原始证据，须补全后才可能合格）。
- **`UNDECIDED` 5 578 条**为 L=3（2—3 个候选子节并列），交人工裁决（`SPLIT_TARGET`），不在本轮强行落位。
- **V63 仅 26 条**：v0 以 `bsd/linux` 强特征词归卷，实际关系史候选多散在 V18／V22／V27，待 T301 人工复核。
- **未做**：T302 疑库、T303 哈希对账、T307 入纲填充、T317 改题、T325 组内对账。上述依赖本表结果，另批推进。

## 四、复现命令

```text
cargo build --release -p claimaudit
./00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/claimaudit.exe \
  --root . judge --group 2 --limit 200000 --sample 12      # dry-run
./…/claimaudit.exe --root . judge --group 2 --limit 2000 --apply   # 分批写（可续跑）
```

- 断点续跑：输出库已有 `claim_id` 自动跳过；`INSERT OR REPLACE` 保证重跑幂等。
- 写库门禁：`dbtool audit guard --db historical_claims_audit`（源库只读）＋`dbtool audit guard-path --db <g2 库>`；本轮不写主库、不新增 claim，水位锁 `probe` 无主锁，故未 acquire。
