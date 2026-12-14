"""写 changelog：008-5 T318 填充 b060 V68 4.7.5（建议性文本·4.7 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b060：V68 4.7.5 skeleton→filled（建议性文本对组织无强制力；4.7 章收口）"
CONTENT = (
    "008-5 第五十九例 T318。4.7.5「指南自愿遵从管不着谁」：复用 claim CL-RM-499579＋ref 10357 两句，不写库。"
    "**语气对照（编程核）**：指南 10357＋10148（26 955 字）must 4／shall 0／should 10／may 11；规则 10147（30 229 字）must 24／shall 4／should 3／may 36，"
    "must 密度差约五倍；指南规范词为 should（引文“Given that the project of one GSoC contributor should not depend…”）非 must，shall 零次。"
    "**无强制力**：无核查机制（Google 审规则不审指南）、无后果，照办出于自愿；与无申诉规则合围成空场，组织在其中裁量。**远观**：建议性文本在开源治理中常见，系降责安排（“官方建议，实施在你”把责任外移组织）。"
    "辨：无强制≠无人理会（指南仍是官方唯一操作文本、具事实权威）。限度：must 四次未逐条判效力、统计不等于意图考据、只核三页与 2026 版。"
    "门禁：V68.4.7.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 338→337；**4.7 章五节全 filled**。"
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
