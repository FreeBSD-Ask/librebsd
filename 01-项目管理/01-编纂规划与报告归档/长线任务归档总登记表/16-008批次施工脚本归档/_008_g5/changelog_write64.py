"""写 changelog：008-5 T318 填充 b059 V68 4.7.4（投入不齐带来指导质量方差）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b059：V68 4.7.4 skeleton→filled（方差四源，官方无数据故只能定性）"
CONTENT = (
    "008-5 第五十八例 T318。4.7.4「投入不齐带来指导质量方差」：复用 claim CL-RM-499579（ref 10359，官方文档 L3）＋ref 10148 两处逐字"
    "（“Some organizations choose to assign more than one mentor…”／“without mentoring in an ‘official’ capacity”）。**方差四源**：导师对数（自愿多寡）／身份正式与否（挂名导师与无名义工并存）／"
    "经验性格（仅 reasonable and patient、无履历；NetBSD 2018 first-time mentor 与老将共带三人，ref 10115）／组织重视程度。**后果**：同一届同一项目名下体验天差地别，名单把方差抹平。"
    "**不可测**：官方不发指导频次、回复时长、满意度数据，评估为里程碑式非日常；学界缺可用数据，只能个案自述与组织自报（偏正面）。**对照**：Gentoo 案尚有评分表可参，指导质量连对照物都无。"
    "限度：四源系归纳非官方分类、“测不出”限公开数据、不评具体组织。门禁：V68.4.7.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 339→338。"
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
