"""写 changelog：008-5 T318 填充 b028 V68 11.6.3（免责声明与参与的时序）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b028：V68 11.6.3 skeleton→filled（免责声明与参与的时序，先退出后声明）"
CONTENT = (
    "008-5 第二十七例 T318。11.6.3「免责声明与参与的时序」：**复用 claim CL-RM-499721 免写库**（ref 11490）。"
    "核心：声明开篇完成时「We tried it for two years…」（tried 过去式、two years 已过完）＋activities 2015 在案/2016 缺载，"
    "证先退出（2015 末次）后声明（2017-04-03），时序决定声明为事后总结而非事前预告；不可将发帖日当停止日、把参与史凭空拉长两年。"
    "DOC_MINE ref11490#0 官方文档 L4，`>` 引「We tried it for two years…」（asis 与 joined 均 True）。论内部时序（回望—归因—决断）与外部时序相反；"
    "「先停后说」可确证、「何时决定停」不可确证（守时序分析边界）；承 11.6.4/11.6.5。"
    "**坑**：直角 4 弯化；CJK 984 补两段达 1277。摘要 quote 为单行形式（与 b016 分行版不同，均逐字）。门禁：V68.11.6.3 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 369→368。"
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