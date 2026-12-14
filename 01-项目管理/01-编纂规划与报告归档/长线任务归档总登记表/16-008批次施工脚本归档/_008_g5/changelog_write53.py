"""写 changelog：008-5 T318 填充 b048 V68 4.5.3（自述动机是适配社区）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b048：V68 4.5.3 skeleton→filled（适配社区之说：效力与三重限度）"
CONTENT = (
    "008-5 第四十七例 T318。4.5.3「自述动机是适配社区」：复用 ref 11524／claim CL-RM-499854；两 `>` 引文取管理员回信转引"
    "（「if you want to run GSoC your own way, apply as an organization yourself…」「You can’t blame gentoo mentors for not selecting a project that has "
    "nothing to do with gentoo…」）逐字。**拆三层**：项目归属／人的归属（愿留下，与 4.4.1 同一事）／组织者便利。效力：直白表达「为社区添人」之组织利益；"
    "限度：事后、单方、未见于事前文本，且与 Ideas 页宣告 imapfw 为项目之口径不一（宣告与排除两套口径）。**定性之变**：按评分为「最优者落选」（程序问题），"
    "按适配为「不相干者未选」（标准问题），两问并存难简单归因。管理员动机不推测。门禁：V68.4.5.3 零 FAIL、subsection-design PASS 3、md-bold 0。"
    "V68 skeleton 350→349。"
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
