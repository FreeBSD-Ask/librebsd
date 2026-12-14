"""写 changelog：008-5 T318 填充 b063 V68 4.12.3（追查消失者止于组织内部）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b063：V68 4.12.3 skeleton→filled（追查是 help、止于内部）"
CONTENT = (
    "008-5 第六十二例 T318。4.12.3「追查消失者止于组织内部」：复用 claim CL-RM-499188（ref 10147，官方文档 L3）＋ref 10148 追查句逐字。"
    "**细读三点**：主体是组织管理员非 Google／动词 help 非义务／对象含导师不只学生。**规则无补位**：只设移出后果，不设失踪报告、登记或公布（负结果）。"
    "**两重解释**：制度不自知（官方不管人事）＋伦理自觉（不公开私人困境），材料不足分辨主次。**管辖权**：谁的人谁管——裁量归组织，善后也归组织，官方只在两端（给人、给钱）出面（与 4.2、4.3 同构）。"
    "限度：无相关公开条款为据、指南他页未穷尽、数量无数据。门禁：V68.4.12.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 335→334。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-10"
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
