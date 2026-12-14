"""写 changelog：008-5 T318 填充 b045 V68 4.4.5（评审结果说不给申请者听）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b045：V68 4.4.5 skeleton→filled（标准未明示使结果无从解释；反馈仅建议）"
CONTENT = (
    "008-5 第四十四例 T318。4.4.5「评审结果说不给申请者听」：复用 claim CL-RM-499571（ref 10359 导师指南，D2 型仅条目无 fulltext，L3）作 DOC_MINE；"
    "正文两 `>` 引 ref 11524 逐字（「I’m having a hard time to explain our students what they did wrong and why they are not accepted.」"
    "「I’d rather be honest about what happened and why they are disqualified.」）。**论**：解释之难三因——标准缺（评价性解释无尺）、过程暗（程序性解释无据）、渠道无（无权威答复）；"
    "导师只能以「发生了什么」的叙事替代「你差在哪」的评价。指南仅「consider providing feedback」（建议非义务、无内容时限后果规定，与 4.1.4 一致）。"
    "后果：申请者误归因于能力，伤及留存；反面上，标准明示＋规范反馈可把落选转为改进指引。限度：单案、主观陈述、不扩张指南义务。"
    "**坑**：第三 `>` 引文出自无 fulltext 之 ref 10359，逐字校验改以 evidence 行 EV-SUP-005537 原文为准（子串 True）。"
    "门禁：V68.4.4.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 353→352。"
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
