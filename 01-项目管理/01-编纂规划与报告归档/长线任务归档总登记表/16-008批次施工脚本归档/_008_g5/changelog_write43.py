"""写 changelog：008-5 T318 填充 b038 V68 11.8.3（名单与项目页的差距）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b038：V68 11.8.3 skeleton→filled（三层字段差与题名 join 的脆弱）"
CONTENT = (
    "008-5 第三十七例 T318。11.8.3「名单与项目页的差距」：**复用 claim CL-RM-499761 免写库**（ref 10125 Melange 2015 组织页，"
    "Projects 段五项题名、全文无学生名；academic_work→学术记载 L4，D1 ref10125#0）。**字段矩阵**：年表（10191）年／项目数／组织数；"
    "组织页（10125）年／组织／ISC／GSoC 页址／五项题＋简述；项目页（10123）加题／描述／学生名（Leo Grange）。三者仅共年＋组织＋题名，"
    "统计数独属年表、学生名独属项目页，故信息不重叠。**join 分析**：以「年＋组织」锁范围、题名匹配为两段式，题名非主键（无编号、可改写、可重名）故脆弱；"
    "Cirrus KMS 题名两页逐字相同为一例实证。**复原率**：2015 本批 1/5（已取口径非实有）、2014 为 0（无组织页、join 无从谈起）。"
    "结构原因：四套页面不同系统不同目的、无统一 ID，本无跨层键设计。限度三：1/5 是已取口径、未做全库重名统计、组织页无学生名仅限本页。"
    "两 `>` 引文（10123 描述句＋KMS 题名）均逐字。门禁：V68.11.8.3 零 FAIL、subsection-design PASS 3、md-bold 0、outline-dup 无本节点。"
    "V68 skeleton 360→359。"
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