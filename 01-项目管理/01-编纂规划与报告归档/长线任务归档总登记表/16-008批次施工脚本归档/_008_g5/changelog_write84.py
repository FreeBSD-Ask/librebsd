"""写 changelog：008-5 T318 填充 b079 V68 4.10.4（记录义务只及通过面）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b079：V68 4.10.4 skeleton→filled（义务单向→统计偏斜，非造假）"
CONTENT = (
    "008-5 第七十八例 T318。4.10.4「记录义务只及通过面」：复用 claim CL-RM-499572（ref 10147，官方文档 L3）免写库；两 `>` 引文逐字（10147 accepted 句／10148 customary 句）。"
    "**核心**：规则只要求公布通过者、结项报告仅惯例→不记失败不算失职；偏斜＝统计口径（成功率分母只含接受者）而非造假；官方与批评者各说两面、永不同表；"
    "单向三解（目的／责任／形态）材料不判主次；纠偏可给失败定记录面，难在公布失败的代价。与 4.10.1 分工（谁记 vs 为何）。"
    "坑：U+FFFD 1 处当场清零；md-bold 两处 left_missing_space 修毕。门禁：V68.4.10.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 319→318。"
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
