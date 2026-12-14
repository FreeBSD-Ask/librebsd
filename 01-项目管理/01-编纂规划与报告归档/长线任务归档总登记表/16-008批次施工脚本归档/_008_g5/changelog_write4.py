"""写 changelog：T303 10912 OAC 整页补源＋订正误判，MATCH 3500→3501。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T303：10912 OAC 整页补源＋订正 R88 误判，MATCH 3500→3501"
CONTENT = (
    "敏感写（授权 A）。订正 R87/R88 对 10912 的『错挂源』误判：其时间线句与历史句实际就在 OAC CU-551 Finding Aid 整页，"
    "只是 fulltext 仅存 Q1—Q5 引文卡。OAC 对 curl 返 403/429 墙，经 exa 渲染取文 8690 字落盘 fetch/oac.md，导入替换卡片→"
    "read-back 置 text_hash。重跑：003094 转 MATCH（MATCH 3500→3501、QUOTE 39→38）；003098/003138 转 ALL_PARTS_VERBATIM 合法拼合；"
    "003088/003102 为时间线表行拼接→SOURCE_TABLE_REFORMAT。余 36 distinct：LEGIT 15/CARD 6/MAIL 5/ARTIFACT 4/PARTIAL 3/MINOR 2/TABLE_REFORMAT 1；"
    "两库 guard PASS。审计库新增 t303-g5-oac-20261208(179)＋归类批(36)。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-08"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        dup = con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone()
        if dup:
            print("already id=", dup[0]); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("attempt", attempt, repr(e)[:100]); time.sleep(2)