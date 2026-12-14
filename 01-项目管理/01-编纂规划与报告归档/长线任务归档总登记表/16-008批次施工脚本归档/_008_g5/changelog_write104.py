"""写 changelog：008-5 T318 填充 b099 V68 5.6.5（聚合站计数禁用；5.6 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b099：V68 5.6.5 skeleton→filled（聚合站只可作线索；5.6 章收口）"
CONTENT = (
    "008-5 第九十八例 T318。5.6.5「聚合站计数的禁用」：复用 CL-RM-499181（ref 10191 GSoC Past Programs 归档页，L3，D1 落块）。"
    "**论点**：聚合站只给 completed 一层（2025 1261 projects/185 orgs），统计区滞后至 2024；2005 归档仅 10 条 vs 官方 19/18；"
    "故可作量级线索、禁单独支撑点名计数，点名回官方页与状态报告；第三方站口径错配与转述失真（19,000+ 贡献者，CL-RM-499135 旁证）"
    "更不可单用。与 5.6.1 四口径规则互为正反。门禁：V68.5.6.5 零 FAIL、第三十九件 FAIL 0、landing PASS、quote-glyphs 0、bold 0。"
    "V68 skeleton 299→298；**5.6 章 5 节全 filled**。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-12"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already")
            con.close()
            break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close()
        break
    except Exception as e:
        print("retry", repr(e)[:80])
        time.sleep(2)
