"""写 changelog：008-5 T318 填充 b008 V68 11.1.2（组织名单年份跨度，新源 2015 公告）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b008：V68 11.1.2 skeleton→filled（组织名单的年份跨度，两届 2014—2015）"
CONTENT = (
    "008-5 第八例 T318。11.1.2「组织名单的年份跨度」：S2 新登记 ref 11488（Ken Westerback 代表 OpenBSD Foundation "
    "2015-03-04 公告，marc.info openbsd-announce，official_doc、first_hand）＋raw_source；claim CL-RM-499718 + "
    "EV-SUP-005682（quote=「The OpenBSD Foundation is pleased to announce that we have been accepted as a mentoring "
    "organization for Google Summer of Code 2015」逐字），与 2014 公告（ref 11487）、activities 页（ref 10063）三向互证"
    "“2014—2015 两届”。S4 填 11.1.2（status filled，1246 CJK 串写 9 段＋1 段公告原句＋DOC_MINE ref11488#0）；S5 台账"
    "（exceptions V68.11.1.2 open→supplemented＋supplement 1 行）。方法论：跨度界说取“至少两届、其余待核”，不越界断言"
    "“共两届”；公告同构→参与程式化；参与判据＝公告＋activities 两证俱在。"
    "门禁：11.1.2 及第68卷 11.1.x 全零 FAIL、outline-dup/subsection-design 3/3 PASS、md 清。V68 skeleton 388→387。"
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