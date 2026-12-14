"""写 changelog：008-5 T318 填充 b006 V68 11.2.5（首年项目清单收录范围，缺载）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b006：V68 11.2.5 skeleton→filled（首年项目清单收录范围，缺项目级明细）"
CONTENT = (
    "008-5 第六例 T318 填充；V68 11.2 章 11.2.1—5 至此全部 filled（整节收口）。11.2.5「首年项目清单的收录范围」："
    "S2 新登记 ref 11486（Google Open Source Blog 2014-04-21 学生公告，official_doc；ref 11485 被他线并发占用，"
    "动态 max+1 得 11486）＋raw_source SRC-ref:11486；claim CL-RM-499710 + EV-SUP-005674（quote=2014 公告全局统计"
    "「1 307 学生/190 组织/6 313 提案」，逐字），论受理方仅公布全局、不逐组织列名；辅以 Melange 2014 归档可读两例"
    "（kremlin/ian=systembsd、jpouellet/Capsicum），余 3 项项目页本批 JS 重定向未取，属缺载。S4 填 11.2.5"
    "（status filled，1228 CJK 串写 8 段＋1 段公告原句＋DOC_MINE ref11486#0）；S5 台账（exceptions V68.11.2.5 "
    "open→supplemented＋supplement 1 行）。方法论：规模已证（5 人）／两例已读／余者缺载，三分不互替，不臆补不虚列。"
    "门禁：11.2.5 及第68卷 11.2.x 全零 FAIL、outline-dup/anchor-pair/subsection-design 3/3 PASS、md 清。"
    "V68 skeleton 390→389；11.2 节 11.2.1—5 全 filled。"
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