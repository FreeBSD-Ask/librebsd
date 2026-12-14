"""写 changelog：008-5 T318 填充 b066 V68 4.13.1（官方拿体验代码留存回应）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b066：V68 4.13.1 skeleton→filled（四把尺并存：三口径＋成功率）"
CONTENT = (
    "008-5 第六十五例 T318。4.13.1「官方拿体验代码留存回应」：复用 claim CL-RM-499467（ref 10029，官方文档 L3，D2）免写库；两 `>` 引文取 ref 10148 逐字"
    "（代码量句／留存自报句）。**三口径**：体验（转述 Why GSoC Matters，未入库不作逐字引）／代码量（发布≠采纳，与 4.6.1 呼应）／留存（组织自报→偏高，与 4.12 沉默面对照）。"
    "**各换一把尺**避开不同之争；加统计页成功率实为四把尺，引官方数字须先问出处。**辨**：回应成效类批评、对程序与记录类（4.3.4、4.12）基本不答；绕开不等于答辩。限度：体验页未入库、三口径系归纳、早年口径未比。"
    "门禁：V68.4.13.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 332→331。"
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
