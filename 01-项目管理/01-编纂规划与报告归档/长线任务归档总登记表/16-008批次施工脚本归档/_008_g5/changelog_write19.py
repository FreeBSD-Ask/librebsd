"""写 changelog：008-5 T318 填充 b013 V68 11.3.2（KMS 所属层位）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b013：V68 11.3.2 skeleton→filled（KMS 驱动的所属层位，内核图形栈）"
CONTENT = (
    "008-5 第十三例 T318。11.3.2「KMS 驱动的所属层位」：复用 ref 10123（同 11.3.1），取 DRM/KMS 句（anchor #1 避 11.3.1 "
    "的 #0）；claim CL-RM-499724 + EV-SUP-005688（quote=「With the current progress done on the graphic stack on many "
    "operating systems, the DRM/KMS infrastructure is now used by several BSDs, including OpenBSD.」逐字），证 Cirrus "
    "KMS 属内核图形栈 DRM/KMS 驱动层，与 2014 systembsd（ports 层 D-Bus 垫片）层位对照。S4 填 11.3.2（status filled，"
    "1238 CJK 串写多段＋1 段原文＋DOC_MINE ref10123#1）；S5 台账（exceptions V68.11.3.2 open→supplemented＋supplement "
    "1 行）。方法论：层位判断≠采纳结果（项目页写“write a new KMS driver”是目标非已合并）；层位清则后文谈投入产出的账目清。"
    "门禁：11.3.2 及第68卷 11.3.x 全零 FAIL、outline-dup/md 清。V68 skeleton 383→382。"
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