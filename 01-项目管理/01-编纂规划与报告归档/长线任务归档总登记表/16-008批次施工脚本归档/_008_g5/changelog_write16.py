"""写 changelog：008-5 T318 填充 b010 V68 11.1.4（两度参与规模数值）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b010：V68 11.1.4 skeleton→filled（两度参与的规模数值，两届各 5 人）"
CONTENT = (
    "008-5 第十例 T318。11.1.4「两度参与的规模数值」：复用 ref 10063（activities 页），取 2015 年句（2014 句已用于 "
    "11.2.1），anchor #2015 避同锚；claim CL-RM-499720 + EV-SUP-005684（quote=「The foundation was a participating "
    "organization in Google Summer of Code, 2015, with 5 participating students」逐字），与 2014 句对照证两届各 5 人、"
    "规模持平未扩大。S4 填 11.1.4（status filled，1217 CJK 串写多段＋1 段原句＋DOC_MINE ref10063#2015）；S5 台账"
    "（exceptions V68.11.1.4 open→supplemented＋supplement 1 行）。方法论：常数 5 的可比性；辨“5 学生≠5 名额”"
    "（DragonFly 2008 记 7 slots 列 6 项目，slots≠项目数）；5 人系基金会口径非官方逐名核对；持平本身即可记之史实。"
    "门禁：11.1.4 及第68卷 11.1.x 全零 FAIL、outline-dup/subsection-design 3/3 PASS、md 清。V68 skeleton 386→385。"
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