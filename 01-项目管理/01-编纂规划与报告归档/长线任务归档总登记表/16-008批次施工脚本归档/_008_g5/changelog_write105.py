"""写 changelog：008-5 T318 填充 b100 V68 5.7.1+5.7.2（2016 两项制度变更）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b100：V68 5.7.1+5.7.2 skeleton→filled（2016 两项制度变更，新源 2016Q3 报告）"
CONTENT = (
    "008-5 第九十九例 T318。5.7.1「非提交者任共同导师」＋5.7.2「外部仓库的正式接纳」：新源 ref 11557（FreeBSD 2016Q3 状态"
    "报告，curl 抓取清洗入库，D1 落块，L3，claim CL-RM-500042，3 evidence）。**5.7.1**：首次接受非 src 提交者任共同导师"
    "（well-known members not src committers），导师资格与提交权脱钩、导师池扩大；与 5.4.5 缺口函数呼应。**5.7.2**：Perforce "
    "管理问题促成正式接受外部仓库（尤其 GitHub），托管方式转折；与 5.5 失落样本呼应（Perforce 后终止致不可追回）——托管转向"
    "从制度层面解可追回性问题。两节均记限度（无人数名单、未区分项目、管理问题未展开）。门禁：5.7.1/5.7.2 零 FAIL、landing PASS、"
    "quote-glyphs 0、bold 0；第三十九件 FAIL 1 为他线 V07 C8b（只披露）。V68 skeleton 298→296。"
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
