"""写 changelog：008-5 T318 填充 b051 V68 4.6.1（参与不构成任何保证；订正时序）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b051：V68 4.6.1 skeleton→filled（usual disclaimer 入场而非退出；新 claim 499878）"
CONTENT = (
    "008-5 第五十例 T318。4.6.1「参与编程之夏不构成任何保证」：**为 ref 11487 免责句新登记 claim CL-RM-499878＋evidence EV-SUP-005808**"
    "（官方文档 L4；guard PASS 498 773＝distinct、lock count1、rotate pre/post、release not_owner 后 probe tag 空未 --force）。"
    "**0 信任订正 design 注**：原注称声明发布于 2017-04-03 退出之后，实测免责句在 openbsd-misc 2014-07-01 获接纳公告之内，早于退出两年余；2017 退出声明无免责段（11.6.5 负结果已证）。"
    "**文本分析**：does *not* guarantee 绝对否定／焦点在成果去向非参与／usual disclaimer 为一贯立场；并引「This will be our first year doing this…」证首年试行。"
    "声明的三方对象（学生/社区/Google）；非法律免责而是期望管理，与 Google 裁量条款分工（流程 vs 成果归属）；自决权之书面化。限度：仅 2014 一份、传播效果不可测、定性为分析。"
    "两 `>` 引文逐字（含 `*not*` 单星号，md-bold 不触发）。门禁：V68.4.6.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 347→346；4.6 章首节。"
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
