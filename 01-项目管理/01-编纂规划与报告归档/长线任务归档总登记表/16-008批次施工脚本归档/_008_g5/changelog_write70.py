"""写 changelog：008-5 T318 填充 b065 V68 4.12.5（补档只能翻邮件与年报）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b065：V68 4.12.5 skeleton→filled（补档两主路与偶然留存）"
CONTENT = (
    "008-5 第六十四例 T318。4.12.5「补档只能翻邮件与年报」：复用 claim CL-RM-499720（ref 10063，官方文档 L3）免写库；两 `>` 引文逐字"
    "（activities 2015 参与句／ref 10126 邮件头“From openbsd-misc Mon Apr 03 04:16:21 2017”）。**两主路各有残缺**：年报只写“值得写的”一行、列表只收“有人写出来的”、存档常不全；"
    "第三条路（个人博客／wiki／演讲）属偶然留存不成系统。**不对称**：两路对通过者冗余、对未通过者贫瘠，补档收益只在边缘。全貌须官方本不存在的登记，非补档能造。"
    "限度：只举 OpenBSD 一家、存档完整性未测、博客覆盖面不可估。门禁：V68.4.12.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 333→332。"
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
