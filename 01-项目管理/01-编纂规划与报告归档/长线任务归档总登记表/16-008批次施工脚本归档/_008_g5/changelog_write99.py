"""写 changelog：008-5 T318 填充 b094 V68 5.5.3（归属—追回分离；章际分工）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b094：V68 5.5.3 skeleton→filled（归属—追回分离；本章与第 11 章分工）"
CONTENT = (
    "008-5 第九十三例 T318。5.5.3「未通过样本的分工归属」：新 claim CL-RM-500013（Jake Freeland 2022-04-08 追索 2008 "
    "rfrench_mpls Perforce 工作 + Warner Losh 2022-04-09 回复：Perforce 已过期无许可、个人副本无该项目、Wayback 不完整；"
    "3 条 evidence，ROW_MINE 型，L4）。**论点**：归属可定（2008/soc2008/rfrench_mpls/原开发者）与内容可得是两件事；本章按"
    "“一手材料所在”收样本（5.5.1 未通过、5.5.2 失落），横向失败族归类见第 11 章 11.4（证据链构成），两切面不重叠。"
    "限度：人证与档案均不完整、内容不可得不反推项目未通过。门禁：V68.5.5.3 零 FAIL、第三十九件 FAIL 0、landing L1—L19 PASS、"
    "quote-glyphs 0、bold 0。V68 skeleton 303→302。"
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