"""写 changelog：008-5 T318 填充 b088 V68 4.8.2（常驻转化拿不出比例）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b088：V68 4.8.2 skeleton→filled（转化比例未测；落差说无据）"
CONTENT = (
    "008-5 第八十七例 T318。4.8.2「常驻转化拿不出比例」：复用 claim CL-RM-499974（ref 11538 摘要，L3）免写库；`>` 引文逐字（“students enter GSoC for an enriching experience, not necessarily to become frequent contributors”）。"
    "**核心**：比例拿不出——追踪对象散（无统一 ID）、「常驻」口径不一（补丁/转项目/转导师）、无人有义务统计。**两批评之分层**：「转化低」未测；「预期落差」更强而无据（摘要暗示多数本无期望，官方亦未承诺）。"
    "案例只能证存在不能证率。**可估三要件**：录取名单、跨仓库检索、常驻定义——方法可行而无人做。限度：仅摘要、口径须定义、自报有正向偏差。"
    "门禁：V68.4.8.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 310→309。"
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
