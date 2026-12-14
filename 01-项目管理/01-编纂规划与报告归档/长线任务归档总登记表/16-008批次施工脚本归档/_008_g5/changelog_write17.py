"""写 changelog：008-5 T318 填充 b011 V68 11.1.5（退出声明与参与终结）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b011：V68 11.1.5 skeleton→filled（退出声明与参与终结，2017-04-03）"
CONTENT = (
    "008-5 第十一例 T318。11.1.5「退出声明与参与终结」：S2 新登记 ref 11490（Bob Beck 2017-04-03 openbsd-misc 退出声明，"
    "official_doc、first_hand）＋raw_source；claim CL-RM-499721 + EV-SUP-005685（quote=「We tried it for two years, it was "
    "too much effort on the part of the foundation organizers mentors to deal with the bureaucracy involved, and we didn't "
    "really see enough return in terms of new developers to the project」逐字），2020…… 实为 2017-04-03 声明：两年参与、"
    "官僚负担、回报不足、Ken Westerback 与 Bob Beck 两名承办者不愿再做。S4 填 11.1.5（status filled，1202 CJK 串写多段＋"
    "1 段原文＋DOC_MINE ref11490#0）；S5 台账（exceptions V68.11.1.5 open→supplemented＋supplement 1 行）。方法论：三层分开"
    "（最后一次在案参与 2015／未在案年份 2016 缺载／明示退出 2017-04-03）不压成一句；退出理由两层（成本+回报）是评估 GSoC "
    "对成熟 BSD 项目相宜性的一手依据。门禁：11.1.5 及第68卷 11.1.x 全零 FAIL、outline-dup/subsection-design 3/3 PASS、md 清。"
    "V68 skeleton 385→384。"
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