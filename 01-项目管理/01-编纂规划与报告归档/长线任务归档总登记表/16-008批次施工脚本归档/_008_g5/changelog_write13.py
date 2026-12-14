"""写 changelog：008-5 T318 填充 b007 V68 11.1.1（基金会为参与主体，新源 Bob Beck 公告）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b007：V68 11.1.1 skeleton→filled（基金会为参与主体，新源 Bob Beck 公告免责声明）"
CONTENT = (
    "008-5 第七例 T318；V68 第 11 章开篇。11.1.1「基金会为参与主体」：S2 新登记 ref 11487（Bob Beck 代表 OpenBSD "
    "Foundation 2014-02-25 公告，marc.info openbsd-misc，official_doc，first_hand）＋raw_source；claim CL-RM-499717 + "
    "EV-SUP-005681（quote=免责声明「doing anything with GSOC does *not* guarantee the result will end up in OpenBSD "
    "or any related project」，逐字），证参与主体为基金会法人、明示参与≠项目采纳。mat 9132（pending）所指即此句、已据公告核证。"
    "S4 填 11.1.1（status filled，1246 CJK 串写 8 段＋1 段免责声明原句＋DOC_MINE ref11487#0）；S5 台账（exceptions "
    "V68.11.1.1 open→supplemented＋supplement 1 行）。方法论：身份须辨（基金会法人 vs 项目），两层线不合并。"
    "门禁：11.1.1 零 FAIL、outline-dup/anchor-pair/subsection-design 3/3 PASS、md 清。V68 skeleton 389→388。"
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