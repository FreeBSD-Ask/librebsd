"""写 changelog：008-5 T318 填充 b081 V68 4.11.1（写作占便宜未必适任）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b081：V68 4.11.1 skeleton→filled（英语唯一媒介；Weidman 之说）"
CONTENT = (
    "008-5 第八十例 T318。4.11.1「写作占便宜未必适任」：复用 claim CL-RM-499100（ref 10147，官方文档 L3）免写库；三 `>` 引文：规则两处（10147 逐字，其一跨行截断注明）"
    "＋Weidman 之说（ref 11355 无 fulltext，以 claim 499099 的 evidence 原文逐字核）。**规则**：英语为唯一通信语言、译本歧义以英文为准。**Weidman**：写作与英语优者「有时」胜过技能最匹配者（感受非统计）。"
    "机制三层（可读性第一印象／唯一沟通媒介／易判维度压过难判维度）；规模不可知（无评审数据）。**偏差≠歧视**：规则对所有参与者，偏差来自媒介；但中立≠结果公平。与 4.11.5 制度回应呼应。"
    "**待核**：Weidman／Weideman 姓名两形并存。门禁：V68.4.11.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 317→316。"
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
