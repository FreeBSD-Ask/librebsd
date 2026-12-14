"""写 changelog：008-5 T318 填充 b070 V68 4.13.5（争点清单；第 4 章 4.1-4.13 部分收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b070：V68 4.13.5 skeleton→filled（争点十条状态三分，4.13 章收口）"
CONTENT = (
    "008-5 第六十九例 T318。4.13.5「争点清单留待内容批」：复用 claim CL-RM-499572（ref 10147，官方文档 L3）＋`>` 裁量句逐字，不写库。"
    "**十条争点·状态三分**：已确（裁量权、无申诉、评分无约束个案、隐性标准个案、导师无标准、未通过率口径、沉默面存在）／待补（分配实况、翻盘普遍度、他组织标准、内部选导师、落选率估法、镀金比例）／"
    "不可知（分配实况、退出者去向、语言偏差规模、津贴纵向效应）／评价层（申诉应否、镀金普遍度）。**结构观察**：多数批评落在「程序与记录不可核」而非「成效错误」。"
    "**自我修正**：初稿把 arXiv 调查的 44% 写成「已确」并引 ref 1910.05798，但该 ref 因锁争用尚未入库——按不引库外 ref 之规矩改为「比例待补」并注明。"
    "限度：清单为归纳、状态可变动、非穷尽。门禁：V68.4.13.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 328→327。"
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
