# -*- coding: utf-8 -*-
"""008-6 · g6-b004 changelog 写入（id=3850）。"""
import duckdb

C = "01-项目管理/00-变更记录/changelog.duckdb"
con = duckdb.connect(C)
nid = con.execute("select coalesce(max(id),0)+1 from entries").fetchone()[0]
summary = ("008-6 g6-b004 可疑清单切分为分批派单件："
           "17 511 可疑行按卷断批 41 批（V36 16 665／V51 715／V12 56／V02 38／V17 33／V53 1／NONE 3），"
           "每批 ≤500 条落 script/008_6/batches/bNNN.tsv（13 列：claim_id/卷/章/机判五态/六维/claim_text/首条 quote），"
           "plan 表 _g6.review_batch_b004；T314 自检 S1—S4 PASS（覆盖无重漏、不跨卷、tsv 完整、plan 一致）；"
           "纯清单结构化，不执行人工复核（U-07 规模待裁）")
content = (
    "## 008-6 g6-b004 可疑清单切分（2026-12-07）\n\n"
    "- 输入：`_g6.suspect_b003` 17 511 可疑行（batch 008-6-b003-suspect-20261207，精确 100%/召回 58%）。\n"
    "- 卷映射：slot target_uid 形如 `V-NNN` 取卷号；子节 `SS-*` 取 `target_set.path` 首段；`NONE`（REJECTED 3 条）单列 V-??。\n"
    "- 切批：按 (卷,章,claim_id) 排序、**卷边界断批**（一批不跨卷，便于按卷派单），每批 ≤500 条。\n"
    "- 产出：`script/008_6/batches/b001—b041.tsv`（临时件不入库）＋ `_g6.review_batch_b004` plan 表（41 行，dispatched=false）。\n"
    "- 卷分布：V36 16 665（b004—b037）／V51 715（b038—b039）／V12 56（b002）／V02 38（b001）／V17 33（b003）／V53 1（b040）／V-?? 3（b041）。\n"
    "- T314 自检 S1—S4：覆盖一致（17 511 无重漏）、不跨卷、tsv 13 列完整、plan first/last 对齐 → PASS。\n"
    "- 边界：纯清单结构化；**不执行人工复核**（全量规模与节奏属 U-07 待裁）；临时脚本 `script/008_6/T301d/T314b` 不入库。\n"
    "- 门禁：guard-path PASS（5 表 92 541 行）；第三十九件 47 项 FAIL 0；第五十件 unsafe 0；sync-baseline 零漂移。\n"
)
con.execute("INSERT INTO entries (id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
            [nid, "2026-12-07", 1, summary, content, "2026-12-07 10:50:00"])
print("written id", nid)
print(con.execute("select id,date,summary from entries order by id desc limit 1").fetchone())
