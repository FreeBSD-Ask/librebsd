# -*- coding: utf-8 -*-
"""008-6 g6-b090 收口：changelog（T303 原始库对账＋T325 组内四判据自检）。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
assert con.execute("select count(*) from entries where id=?", [new_id]).fetchone()[0] == 0
today = "2026-12-12"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = ("008-6 g6-b090：T303 原始库哈希对账（46 030 链接，clean 92.06%）＋T325 组内四判据自检；"
           "新增 source_reconciliation_g6 3 644 差异行")

content = (
    "**T303（claimaudit reconcile --group 6）**：dry-run 与 apply 各一次。链接 46 030，对账 clean 42 386（92.06%）／"
    "HASH_MISMATCH 1 075／QUOTE_ANOMALY 171／LOCATOR_GAP 2 398／MISSING 0；写 `source_reconciliation_g6` 3 644 差异行"
    "（PK claim_id+evidence_id，INSERT OR REPLACE 幂等）。E 回填：1 246 条差异涉及 claim 按 cap 下调 E 并重导五态。"
    "首跑因他线占用 `03-原始史料库/11-邮件列表史料/01-freebsd/db/cu.duckdb`（DuckDB 单写锁）致整库 LOCATOR_GAP，"
    "多出 141 条伪差异；cu.duckdb 释放后以 batch 008-6-b090r 重跑，并将首跑残留 138 行（batch 008-6-b090）删除，"
    "现表内 3 644 行全为 b090r。差异率 7.9%，高于 008-2 的 6.6%（HASH_MISMATCH 2.3% 对 1.1%），主因 V36 旧邮件/代码源文本改动较多，"
    "须在 008-12 合并前按 diff_class 抽样判性（不代改 claim）。"
    "**T325 组内四判据（只读自检）**：①覆盖：slot_assignment_g6 46 008 行、claim_id 唯一 46 008；reconciliation 与 fill_link 的 claim 除本组 T318 新建补充 claim 外全部落在 slot 内；"
    "②一致：fill_link 的 target_uid／claim_id 零悬空；③可复算：judge_ver 两值（`claimaudit-0.3.0-judge-v1` 45 998＋`claimaudit-0.1.0-v1(008-6)` 10，后者为 V17 第 4 章人工批），均可按 batch 追溯；E 回填后五态重导（NEEDS_COMPLETION 34 354／UNDECIDED 8 850／NEEDS_EVIDENCE 2 797／REJECTED 5／QUALIFIED 2）；"
    "④留痕：review_b002 30 行、review_b005 42 行（adj 12）、review_batch_b004 41 行；reviewer_b 45 998 行为 machine-pending-human（FR-017 未闭合，如实披露）。"
    "**未做**：T302 疑库四态与 T320 双库互指仍受旧路径→75 卷映射阻断（疑库 488 open 的 outline_path 多为“全量证据复核增补对照表”等非卷路径，须先经 T304 归一）；V36 余 161 skeleton 经实测：3.5R／7.4R 注记可用但只含驱动与版本条目，4.11R／6.4R 页面已空、6.x 详细注记不可得，"
    "第 3—8 章的分析性 thesis（比较、许可、评价）无注记支撑；V17／V51—V54／V74 仍待 U-03／U-06／U-12 裁定。"
    "门禁：claimaudit verify 九判据 PASS；guard-path PASS（组库 12 表）。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()