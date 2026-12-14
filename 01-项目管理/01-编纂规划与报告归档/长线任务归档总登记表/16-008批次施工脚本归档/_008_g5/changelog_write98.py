"""写 changelog：008-5 T318 填充 b093 V68 5.4.5（转化=缺口函数；5.4 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b093：V68 5.4.5 skeleton→filled（转化=缺口函数；5.4 章 5 节收口）"
CONTENT = (
    "008-5 第九十二例 T318。5.4.5「转化与项目需求的匹配」：复用 claim CL-RM-105091（Sergey Matveychuk 2003-11-13 "
    "freebsd-ports 邮件，L4，ROW_MINE 型）。**论点**：转化是项目当期人力缺口的函数——FreeBSD 队伍有自然流出（大量 committer "
    "长期不活跃、18 个月 Commit Bit Expiration Policy），GSoC 作为补人渠道接住流出（33 人 funnel、9/58）；数百 committer 存量下"
    "GSoC 是边际补充、方向对口才有效；OpenBSD 因缺口不迫切（回报不足）退出（11.1.5）为反面。**限度**：2003 年观察早于 GSoC、"
    "无逐年 committer 数量与到期名单、33 人与 9/58 证据等级不足，只能给判断不能量算函数强度。门禁：V68.5.4.5 零 FAIL、"
    "第三十九件 FAIL 0、landing L1—L19 PASS、quote-glyphs 0、bold 0。V68 skeleton 304→303；**5.4 章 5 节全 filled**。"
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