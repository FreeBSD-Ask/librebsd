"""写 changelog：008-5 T318 填充 b052 V68 4.6.2（声明先于参与）＋b051 日期订正。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b052：V68 4.6.2 skeleton→filled（声明先于参与；并订正 b051 日期 2014-02-25）"
CONTENT = (
    "008-5 第五十一例 T318。4.6.2「声明先于参与的先后」（树内文件名仍为“声明发在退出之后”，标题台账已定名）：**0 信任订正 thesis**——"
    "设计判“声明发布于 2017 退出之后、属事后澄清”，实测免责声明在 2014-02-25 获接纳公告（ref 11487 邮件头 Date）之内，早于 2017-04-03 退出两年余；"
    "退出帖全文无 guarantee／disclaimer 字样（负结果，11.6.5 已做），设计判断两头落空。故声明为事前准入条款而非事后澄清：同一句话早写三年，分量不同。"
    "**b051 日期订正**：b051 原写“2014 年 7 月 1 日”，实为邮件头 2014-02-25（同源既有 evidence EV-SUP-005681 亦记该日）；已 UPDATE claim CL-RM-499878 文本与 time_start／time_end、"
    "evidence EV-SUP-005808 的 event_date 与 anchor（marc m=139328676904326），并同步 4.6.1 正文与 supplement 注。日期勘误批 acquire 报 ok:false（verdict alive，疑短暂存活锁），"
    "未争抢、只改本批两行、写后 tag null、guard PASS（498 773＝distinct）。"
    "**H1 处置**：按 title-design 定名写 H1，文件名保持跟踪件（第三十九件 47 项 FAIL 0 证 H1 为准）。两 `>` 引文逐字（ref 11487 公告句、ref 10126“We tried it for two years”）。"
    "门禁：V68.4.6.2 零 FAIL、subsection-design PASS 3、md-bold 0、title-consistency FAIL 0。V68 skeleton 346→345。"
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
