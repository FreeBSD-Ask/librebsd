"""写 changelog：008-5 T318 填充 b096 V68 5.5.5（未通过记录口径三层；5.5 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b096：V68 5.5.5 skeleton→filled（未通过三层缺载；5.5 章收口）"
CONTENT = (
    "008-5 第九十五例 T318。5.5.5「未通过记录的口径差异」：复用 CL-RM-494001（ref 10165 2019 项目页，L3，D1 落块）。"
    "**论点**：官方页只列 accepted（2019 七名／2016 十五名／2011 十七名），“未通过”至少三层——申请未取（全缺载）、选中未完成"
    "（留入选记录）、完成未落地（入选＋争议记录）；以录取数为分母的失败率只是局部；与 5.6 四口径并读，未通过面是“第五个缺位"
    "口径”（四口径是数不同，未通过侧是无数）。限度：不能推未通过率、个案不代表全貌。**本节 40 处直角引号已人工弯化**。"
    "门禁：V68.5.5.5 零 FAIL、第三十九件 FAIL 0、landing PASS、quote-glyphs 0、bold 0。V68 skeleton 301→300；**5.5 章 5 节全 filled**。"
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