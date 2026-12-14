"""写 changelog：008-5 T318 填充 b077 V68 4.10.2（数字量纲曾被混用）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b077：V68 4.10.2 skeleton→filled（四数实为组织数；量纲混用教训）"
CONTENT = (
    "008-5 第七十六例 T318。4.10.2「数字量纲曾被混用」：复用 claim CL-RM-499092（ref 10029，官方文档 L3，D2）免写库；`>` 引文「198 open source organizations」逐字。"
    "**复算核实**：2017＝198、2018＝206、2019＝201、2020＝199、2021＝199、2022＝198、2023＝168、2024＝195，设计所记「198、201、199、198」恰为 2017／2019／2021／2022 组织数，非未通过数；"
    "故「未通过数常年不等」题面无可靠计量。**防混三法**：摘数带标签、折算标假设、比较先问量纲；另加「回原页指认」复核习惯。**2018 正例**：206 组织 vs 约 174 未成功（折算值），量纲一混连大小都说反。"
    "与 4.10.1 相扣（聚合数诱人被挪用）。限度：仅 2022 条逐字引证、范围相近系经验描述、口径变化未核。坑：直角 2 处弯化；CJK 968→1227 两轮补段。门禁：V68.4.10.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 321→320。"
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
