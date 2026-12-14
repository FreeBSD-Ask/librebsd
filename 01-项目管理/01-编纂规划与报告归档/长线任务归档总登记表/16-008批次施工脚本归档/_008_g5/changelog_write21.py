"""写 changelog：008-5 T318 填充 b015 V68 11.3.4（基金会记录的时点，锚 #2015fin→#3 修正）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b015：V68 11.3.4 skeleton→filled（基金会记录的时点）"
CONTENT = (
    "008-5 第十五例 T318。11.3.4「基金会记录的时点」：复用 ref 10063（activities 页），取 2015 段财务句（新 quote，避 11.1.4 的 "
    "GSoC 句）；claim CL-RM-499726 + EV-SUP-005690（quote=「During 2015 the Foundation paid out $240,000 to support its "
    "activities.」逐字），证 GSoC 句嵌于年度编年体例、记录时点晚于事件时点、首现待存档核。S4 填 11.3.4（1272 CJK 串写多段＋"
    "1 段原文＋DOC_MINE ref10063#3）；S5 台账（exceptions V68.11.3.4 open→supplemented＋supplement 1 行）。**坑**：DOC_MINE 锚块索引"
    "误用 #2015fin 触发 D2 块形不合规（须纯数字），改 #3（ref 10063 未用数字）并同步 evidence anchor。**门禁**：11.3.4 零 FAIL、"
    "outline-dup/md 清（D2 mismatch=1 经 stash 隔离确认属他线、非本批）。V68 skeleton 381→380。"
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