"""写 changelog：008-5 T318 填充 b009 V68 11.1.3（家族序/时间序取舍，新源 DragonFly 2008）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b009：V68 11.1.3 skeleton→filled（家族序与时间序的取舍）"
CONTENT = (
    "008-5 第九例 T318。11.1.3「家族序与时间序的取舍」（编排方法论节）：S2 新登记 ref 11489（DragonFly 官方 "
    "GoogleSoC2008 页，primary、first_hand）＋raw_source；claim CL-RM-499719 + EV-SUP-005683（quote=「We have been "
    "given seven slots: Google GSoC - DragonFly BSD」逐字），以 DragonFly 2008 起点早于 OpenBSD 2014 的事实，"
    "支撑本卷按 BSD 家族序（FreeBSD→NetBSD→OpenBSD→DragonFly）编排、时间序让位于家族序的取舍（造成 OpenBSD 章"
    "起点晚于其后 DragonFly 章的“时间倒错”）。S4 填 11.1.3（status filled，1247 CJK 串写 9 段＋1 段原文＋DOC_MINE "
    "ref11489#0）；S5 台账（exceptions V68.11.1.3 open→supplemented＋supplement 1 行）。方法论：家族序管章际、"
    "时间序管章内，分工不冲突；倒错显式标注，取舍可争议而写明限度。"
    "门禁：11.1.3 及第68卷 11.1.x 全零 FAIL、outline-dup/subsection-design 3/3 PASS、md 清。V68 skeleton 387→386。"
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