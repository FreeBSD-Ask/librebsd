"""写 changelog：008-5 T318 填充 b075 V68 4.9.5（动机是否被改只能存疑；4.9 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b075：V68 4.9.5 skeleton→filled（存疑之精义与解除条件；4.9 章收口）"
CONTENT = (
    "008-5 第七十四例 T318。4.9.5「动机是否被改只能存疑」（4.9 章收口）：复用 claim CL-RM-499174（ref 10029，官方文档 L3，D2）免写库；`>` 引文「92.91% overall success rate」逐字。"
    "**与 4.9.2 分工**：4.9.2 论检验设计与纵向面板之缺，本节厘清「被改造」两读（因果挤出／自选择）为何易混、存疑之精义（两说同等未受检验）与**解除条件三件**（纵向面板／对照或准实验／按动机分组追踪）。"
    "官方成功率不涉动机，以之论动机是口径误用。**反直觉补论**：即使动机被改造，若促成入口而终成维护者亦未必为害；损害动机者可能是程序不公而非钱，须与 4.5 合看。限度：本节不添新证、三读划分分析性、解除条件为方法论设想。"
    "门禁：V68.4.9.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 323→322；**4.9 章五节全 filled**。"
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
