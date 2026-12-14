"""写 changelog：008-5 T318 填充 b050 V68 4.5.5（事后声明只补理由不改结果）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b050：V68 4.5.5 skeleton→filled（事后声明的功能边界）"
CONTENT = (
    "008-5 第四十九例 T318。4.5.5「事后声明只补理由不改结果」：复用 ref 11524／claim CL-RM-499854；三 `>` 引文逐字"
    "（“This late poll was uncalled for.”／“The results of this poll could be put in perspective to get the full picture but this was not done.”）。"
    "**不改结果三层**：不撤销定案、不补偿落选、不约束下次（邮件非规则非档案）。**判据**：事后说明仅当改变结果／规则／记录三者之一才超出说明，本信三项皆未触及。"
    "**价值**：全在史料——无此信则“为何”不可知；本卷以 L4 过程件取用，不裁决只留痕。**格局**：本卷多材料皆事后声明（OpenBSD 退出声明 11.5／免责声明 11.6／Gentoo 回信 本节／activities 年度清单 11.8），"
    "因无规无程序无留痕处史料只能事后补；读时须记动机或修饰、分量止于解释。限度：回信仅片段转引、不能改变结果是就制度而言（事实上它改变了记录）、不可断言 Gentoo 此后未改流程。"
    "门禁：V68.4.5.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 348→347；**4.5 章五节全 filled**。"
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
