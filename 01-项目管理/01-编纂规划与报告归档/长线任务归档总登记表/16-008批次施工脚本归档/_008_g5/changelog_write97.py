"""写 changelog：008-5 T318 填充 b092 V68 5.4.4（转化人数待核）＋5.4.3 订正。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b092：V68 5.4.4 skeleton→filled（9／58 三年粗率；33 人待核）＋5.4.3 订正"
CONTENT = (
    "008-5 第九十一例 T318。5.4.4「转化人数的量值待核」：新源 ref 11555（Murray Stokely 2008-02-29 博客 Where are they now?，"
    "原 freebsd.stokely.org，blogspot 原链 404，Tavily 抓取迁移域名后入库，D1 落块，L4）＋claim CL-RM-499999＋3 条 evidence。"
    "**核心发现**：博客给出 2005—2007 三年 58 名学生分母，正文列 8 名获完整提交权限者名单（Bushkov、Lilleengen、Wang、Paulo、"
    "Rao、Kövesdán、Pisati、Shopova），3-17 评论补 Roman Divacky 亦成 src/ 提交者、称“至少 9 人”——即 9＝8＋1，9/58≈15.5% 为"
    "全书唯一可算率。2019 年 BSDCan“至少 33 人”无名单、无方法（基金会调查不可得）不可复现；两数口径（三年/全跨度）、来源"
    "（个人追踪/基金会调查）、时点（2008/2019）三异，不可相减。**连带订正 5.4.3**：原“率不可算”改为“全跨度不可算、三年窗口"
    "可粗算（9/58）”，并补分母来源与限度。门禁：V68.5.4.3/5.4.4 零 FAIL、第三十九件 FAIL 0、补证链零 FAIL、landing L1—L19 PASS、"
    "quote-glyphs 0、bold 0。V68 skeleton 305→304。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-11"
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