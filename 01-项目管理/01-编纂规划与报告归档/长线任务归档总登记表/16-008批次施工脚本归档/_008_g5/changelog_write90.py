"""写 changelog：008-5 T318 填充 b085 V68 4.11.5（回应止于通信语言统一；4.11 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b085：V68 4.11.5 skeleton→filled（语言回应止于统一；4.11 章收口）"
CONTENT = (
    "008-5 第八十四例 T318。4.11.5「回应止于通信语言统一」（4.11 章收口）：复用 claim CL-RM-499100（ref 10147，官方文档 L3）免写库；两 `>` 引文逐字。"
    "**官方所做**：统一英语＋英文版为准（两层）。**未做**（负结果）：language 零命中、无语言评分／双语通道／母语评审／非母语支持。**三解**：先统一再谈差异／差异难处置／受害者无申诉故无须回应（三点未必互斥）。"
    "**核心批评**：不在统一是错的，而在统一被当成全部——解决沟通不解决公平；与 11.8 沉默面同构（只处理易处理层）。可选方案（明示非评分、母语要点、多语导师）各有代价，只记不主张。"
    "门禁：V68.4.11.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 313→312；**4.11 章五节全 filled**。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-11"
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
