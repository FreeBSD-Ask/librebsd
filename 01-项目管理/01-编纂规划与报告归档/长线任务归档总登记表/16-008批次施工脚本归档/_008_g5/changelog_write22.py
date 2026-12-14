"""写 changelog：008-5 T318 填充 b016 V68 11.3.5（末次判定依据，三层证据链）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b016：V68 11.3.5 skeleton→filled（末次参与的判定依据，三层证据链）"
CONTENT = (
    "008-5 第十六例 T318；V68 11.3 章 11.3.1—5 至此全 filled（整节收口）。11.3.5「末次参与的判定依据」："
    "复用 ref 11490（Bob Beck 2017 退出声明），取 \"Both Ken Westerback and I...Neither of us is willing to do it again\" "
    "句（anchor #1 避 b007 首句 #0）；claim CL-RM-499727 + EV-SUP-005691，论末次判定三层证据链：2015 在案（activities）＋"
    "2016 缺载（页面未证）＋2017 明示退出（点名两人经办不愿再做）；三层按强度排序，2017 声明最强、2016 缺载最弱。"
    "S4 填（1222 CJK 多段＋1 段原文＋DOC_MINE ref11490#1）；S5 台账（exceptions V68.11.3.5 open→supplemented＋supplement 1 行）。"
    "方法论：孤证属性（“唯一记录”须标）；可复核路径（读者照三层核验）。"
    "门禁：11.3.5 及第68卷 11.3.x 全零 FAIL、outline-dup/md 清。V68 skeleton 380→379。"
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