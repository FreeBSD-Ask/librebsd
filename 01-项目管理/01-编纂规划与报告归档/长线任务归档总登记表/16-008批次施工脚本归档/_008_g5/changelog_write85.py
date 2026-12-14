"""写 changelog：008-5 T318 填充 b080 V68 4.10.5（引官方数批评先算偏差；4.10 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b080：V68 4.10.5 skeleton→filled（引数三守则；4.10 章收口）"
CONTENT = (
    "008-5 第七十九例 T318。4.10.5「引官方数批评先算偏差」（4.10 章收口）：复用 claim CL-RM-499295（ref 10029，官方文档 L3，D2）免写库；`>` 引文「92.91% overall success rate」逐字。"
    "**三句守则**：标口径（完成÷录取）、标偏差方向（天然偏高）、标推算假设（成功即完成）。**三反例**：窄口径当全口径、自报当测量（more attractive to potential employers）、量纲混。"
    "**正例**：承认偏差、另立可核之面（无档/无申诉/无程序），以「不可核」为批评对象——比借数之勇更硬。守则双向约束批评者与辩护者。"
    "门禁：V68.4.10.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 318→317；**4.10 章五节全 filled**。"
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
