"""写 changelog：008-5 T318 填充 b021 V68 11.5.1（退出声明的发表日）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b021：V68 11.5.1 skeleton→filled（退出声明的发表日，2017-04-03 04:16:21 UTC）"
CONTENT = (
    "008-5 第二十例 T318。V68 11.5 章首节。11.5.1「退出声明的发表日」：为 ref 10126（marc.info 原帖 txt 存档）"
    "新登记 claim CL-RM-499766＋EV-SUP-005716（academic_work→学术记载 D1 块 ref10126#0），钉退出声明确切时点："
    "2017-04-03 04:16:21 UTC 于 openbsd-misc 发表，主题「Re: Why isn't OpenBSD in Google Summer of Code 2017?...」，发件人 Bob Beck。"
    "逐字引「From openbsd-misc Mon Apr 03 04:16:21 2017」＋「Date: Mon, 03 Apr 2017 04:16:21 +0000」（投递行与 Date 头互证）。"
    "论发表日≠事件日（公开宣告时点可核、心里定下不可考）；渠道 openbsd-misc（半公开技术列表，非官方公告，埋 11.5.4 组织页取回线索）；"
    "档案可靠性（取 marc 存档原帖头部、不取二手转引）；时区须连带 +0000 抄全。"
    "**坑**：① 门禁首跑报 CID CL-RM-499766「不存在」，核实库中确有（supported/b021/link=1），系门禁读快照滞后，重跑即消（同期他卷 CL-RM-499732/733 亦同）。"
    "② 锁 b021 先被 008-6-g6-b049 占，poll 等释放后 acquire ok；release 又被他会话持有→not_owner 不 --force。"
    "**门禁**：11.5.1 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 376→375。"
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