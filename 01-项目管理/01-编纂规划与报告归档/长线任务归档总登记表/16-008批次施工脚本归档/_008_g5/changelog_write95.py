"""写 changelog：008-5 T318 填充 b090 V68 4.8.3（简历收益个案两库皆无；第 4 章全章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b090：V68 4.8.3 skeleton→filled（个案负结果；第 4 章全章 65 节收口）"
CONTENT = (
    "008-5 第八十九例 T318。4.8.3「简历收益个案两库皆无」：复用 claim CL-RM-499974（ref 11538 摘要，L3）免写库；`>` 引文逐字（摘要句）。"
    "**负结果**：claim 库与全文库均无「简历收益 vs 代码产出不同步」个案（简历类 claim 均属他事）；Why GSoC Matters 页（本批另取未入库）只述组织收益，仅转引并注明。"
    "**三因**：隐私、渠道（LinkedIn 非开源档案）、时间（数年之后）。**四格分析**：产出×收益，支持镀金批评者唯「低产出高收益」一格，尚无一格实例；无记录可批「没有记录」不可批「记录显示如何」。"
    "与 4.8.4 相扣（结构把收益系于成果）。限度：非穷尽、转引等级不足、四格系推演。门禁：V68.4.8.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 308→307；**第 4 章 65 节全 filled**。"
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
