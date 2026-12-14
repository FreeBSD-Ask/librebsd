"""写 changelog：008-5 T318 填充 b002 V68 11.2.1（S1-S5 端到端）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b002：V68 11.2.1 skeleton→filled（S1—S5 端到端）"
CONTENT = (
    "008-5 第二例真实 T318 小节填充。11.2.1「五名学生的首年规模」：S3 登记 1 claim（CL-RM-499693 + EV-SUP-005658，"
    "单源 ref 10063 OpenBSD 基金会 Activities 页，raw_source 表定 academic_work〔迁移投影占位、待文献线核〕，块抬头随表定"
    "「学术记载」L4，原文 2014/2015 各 5 participating students）→S4 填 11.2.1（status filled，1230 CJK 串写 6 段＋2 段原句"
    "＋DOC_MINE D1 块 ref10063#0）→S5 台账（exceptions V68.11.2.1 open→supplemented＋supplement 1 行）。"
    "两坑订正：①DOC_MINE 锚须带块索引 #0（ref10063#0，非裸 ref10063）；②块抬头须随 raw_source.source_type 表定"
    "（academic_work→学术记载，非凭直觉 official_doc）。门禁：supplement-chain 11.2.1 零 FAIL（全局 567 系他线既有）、"
    "outline-dup/anchor-pair-order/subsection-design 3/3 PASS、md-quote-glyphs/markdown-lint 清、sync-baseline 零漂移、"
    "longline-status PASS。V68 skeleton 394→393。管线在纯空骨架（section_note 已带一手源指针）上复证通过。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)
