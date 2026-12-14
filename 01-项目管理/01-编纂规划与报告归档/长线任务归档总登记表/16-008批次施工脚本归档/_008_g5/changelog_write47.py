"""写 changelog：008-5 T318 填充 b042 V68 4.3.3（技术优先的失效条件）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b042：V68 4.3.3 skeleton→filled（技术优先失效三形态，复用 ref11524）"
CONTENT = (
    "008-5 第四十一例 T318。4.3.3「技术优先一进终审就失效」：复用 ref 11524／claim CL-RM-499854 免写库。"
    "定义技术优先＝评审给序、终审按序取人；Gentoo 案技术序已排（4.14／4.0 居前）且有当事导师「There were grades of technical review "
    "already available to decide.」逐字为据。失效=偏好投票换尺（偏好无刻度、不可复核）。**三形态**：替换（本案）／加权（技术在场而权重不公开）／否决（一票剔除）。"
    "**判据**：看定案依据是否仍为技术评分，不看结果是否偏离（免两误判）。**失效≠违规**：裁量本归管理员（4.1.2／4.2.1），技术优先是惯例非制度。"
    "**代价**：可解释性断裂（落选者问不出「差在哪一项」）。限度三：单一案单一视角、投票是否夹带技术讨论未载、三形态仅实证其一。"
    "门禁：V68.4.3.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 356→355。"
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