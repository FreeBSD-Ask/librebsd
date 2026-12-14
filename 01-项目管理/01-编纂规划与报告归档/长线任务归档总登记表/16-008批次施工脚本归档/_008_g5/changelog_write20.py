"""写 changelog：008-5 T318 填充 b014 V68 11.3.3（项目名目逐项登记，订正 thesis）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b014：V68 11.3.3 skeleton→filled（录取项目名目逐项登记，订正「除 KMS 外无一手」）"
CONTENT = (
    "008-5 第十四例 T318。11.3.3「录取项目名目的逐项登记」：复用 b012 已登记的 CL-RM-499722 + EV-SUP-005686（ref 11491 "
    "Melange 2015 项目页 kremlin，Ian Sutton ARM SD/MMC）；DOC_MINE ref11491#0。**0 信任订正 thesis**：设计 thesis 原为“除 KMS "
    "一项外其余 4 名无一手”，本批续查得第二项一手（Ian Sutton ARM SD/MMC），据实订正为“至少两项一手（Cirrus KMS＋Ian Sutton "
    "ARM SD/MMC）、余约 3 项缺载存疑”——设计判断向材料让步。S4 填 11.3.3（status filled，1217 CJK 串写多段＋1 段原文＋块 "
    "ref11491#0）；S5 台账（exceptions V68.11.3.3 open→supplemented＋supplement 1 行 11491/499722）。方法论：登记只登项目页"
    "可确证三栏（名/学生/目标），不越栏补“是否录取/完成/去向”；第二项为 2014 systembsd 学生跨届续作；末次参与非全然收摊。"
    "门禁：11.3.3 及第68卷 11.3.x 全零 FAIL、outline-dup/md 清。V68 skeleton 382→381。"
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