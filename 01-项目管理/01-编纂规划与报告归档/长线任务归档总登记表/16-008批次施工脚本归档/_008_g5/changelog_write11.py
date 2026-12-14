"""写 changelog：008-5 T318 填充 b005 V68 11.2.4（零参与年否定断言，方法论反思）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b005：V68 11.2.4 skeleton→filled（零参与年否定断言，方法论反思）"
CONTENT = (
    "008-5 第五例 T318 填充，首个「否定断言（缺载证据）」节。11.2.4「零参与年的否定断言」：以 activities 页 2013 年度条目"
    "原文（列捐款收支/网络费/Cybera/KMS 赞助、无 GSoC）作缺载的正面证据，claim 表述为「2012—2013 条目未载 GSoC、2014 首载、"
    "2011 及更早本批未取全」，绝不升格为「2010—2013 无参与」（absence of evidence ≠ evidence of absence，0 信任）。"
    "S3 登记 claim CL-RM-499703 + EV-SUP-005667（quote=2013 段原文 398 字，脚本动态提取并断言不含 GSoC；499698—702 "
    "被他线并发占用，动态号 703）；S4 填 11.2.4（status filled，1242 CJK 串写 8 段＋1 段 4 行原句＋DOC_MINE ref10063#2，"
    "锚 #2 避 11.2.1 的 #0）；S5 台账（exceptions V68.11.2.4 open→supplemented＋supplement 1 行）。"
    "方法论价值：否定断言须定性（缺载）/定量（仅「条目未列」非「那年无」）/定范围（仅限该页记事项）。"
    "门禁：supplement-chain 11.2.4 及第68卷 11.2.x 全零 FAIL、outline-dup/anchor-pair/subsection-design 3/3 PASS、md 清。"
    "V68 skeleton 391→390。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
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