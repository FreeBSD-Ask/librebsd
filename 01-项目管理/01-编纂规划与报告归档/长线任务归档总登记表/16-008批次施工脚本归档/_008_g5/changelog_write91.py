"""写 changelog：008-5 T318 填充 b086 V68 4.8.1（为资历与名头而来）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b086：V68 4.8.1 skeleton→filled（资历动机有据但仅“之一”）"
CONTENT = (
    "008-5 第八十五例 T318。4.8.1「为资历与名头而来」：**新补源写库**——ref 11538（Silva 等《GSoC: Student Motivations and Contributions》，JSS 2020，arXiv 1910.05798 摘要入库；快照 07-网页参考/20261210_arxiv_1910_05798_gsoc_student_motivations.html，1 007 字）＋"
    "evidence EV-SUP-005891＋claim CL-RM-499974（L3）。写库：guard PASS、lock acquire 成功后执行、release not_owner（probe 后 tag 空，未 --force）。"
    "`>` 引文为摘要两句逐字。**三层论证**：存在（摘要明言工作经历＋组织名入简历）／主导（未证，比例待全文）／排挤（未证）；镀金批评只到第一层。"
    "**辨析**：有动机≠主导≠唯一；组织名效应与 11.7 三方对照耦合；动机与产出之间有导师/评审/工期关口，不能以动机论人；摘要首句「未必成为常驻贡献者」示动机复杂。"
    "限度：仅摘要、调查年份待全文核、自报偏差。门禁：V68.4.8.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 312→311。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-11"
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
