"""写 changelog：008-5 T318 首节填充 V68 10.4.2（S1-S5 端到端）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 首节填充：V68 10.4.2 skeleton→filled（S1—S5 端到端）"
CONTENT = (
    "008-5 首个真实 T318 小节填充。S3 登记 2 claim（CL-RM-499674/5 + EV-SUP-005639/40，源 ref 10115/10116 全文，"
    "academic_work→学术记载，Kamil 第一人称→L4，号动态取 max+1 避并发撞号）→S4 填 10.4.2（status filled，1317 CJK 叙述 + "
    "2 段长引文 + 2 DOC_MINE D1 块 ref10115#0/ref10116#0）→S5 台账（exceptions V68.10.4.2 open→supplemented + supplement 2 行）。"
    "门禁全 PASS：audit-supplement-chain（D1/D2/D6 清）、outline-dup、anchor-pair-order、subsection-design 3/3、md 门禁。"
    "管线跑通；余 1218 skeleton 照此批推进。"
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
