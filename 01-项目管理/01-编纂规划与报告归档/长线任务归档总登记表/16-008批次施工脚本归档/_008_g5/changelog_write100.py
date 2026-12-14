"""写 changelog：008-5 T318 填充 b095 V68 5.5.4（可追回性=副本问题）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b095：V68 5.5.4 skeleton→filled（可追回性取决于当年是否留副本）"
CONTENT = (
    "008-5 第九十四例 T318。5.5.4「遗失工作的可追回性」：复用 CL-RM-500013（Losh 2022-04-09 回复，L4，ROW_MINE 型；"
    "本节点落 947236 块）。**论点**：追回＝找副本。反例 rfrench_mpls（2008，仅 Perforce 载体）：服务终止、许可失效、二进制"
    "过期；Losh 个人 perforce 副本无该项目；Wayback 快照不完整——三路同断。正例 2005 年 Bushkov／Pisati 在邮件附 tarball 与"
    "镜像（5.5.2 已录），邮件存档成第二载体。**三条依赖**：仓库快照／个人存档／原开发者。限度：两个案对照非普查、"
    "“不可追”限于本卷材料与当前检索、tarball 链接未逐条验证。门禁：V68.5.5.4 零 FAIL、第三十九件 FAIL 0、landing PASS、"
    "quote-glyphs 0、bold 0。V68 skeleton 302→301。"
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