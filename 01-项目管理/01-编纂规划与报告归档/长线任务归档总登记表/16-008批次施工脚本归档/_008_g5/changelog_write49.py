"""写 changelog：008-5 T318 填充 b044 V68 4.4.4（标准不明提案没法对症）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b044：V68 4.4.4 skeleton→filled（隐性标准内明外暗，提案无从对症）"
CONTENT = (
    "008-5 第四十三例 T318。4.4.4「标准不明提案没法对症」：复用 ref 11524／claim CL-RM-499854 免写库。**核心**：愿留下为隐性标准，"
    "管理员「不止一次强调」而学生事后才知（「In the selection criteria, the org admin emphasized more than once that “planing to be involved with "
    "gentoo in the future” was a contributing factor in the decision.」逐字）；连组织内导师亦未预期（「As mentors for imapfw we were not expecting…」逐字）。"
    "**论点**：标准组织内明、组织外暗；提案只能对己写、无从对症；技术评分与暗标两把尺各量各的，故技术居前亦可落选；「须问才知」反证信息不对称；"
    "隐性标准多为内部默契，省事而抬门槛。导师自省句（「Perhaps I should have asked what are the exact criteria…」）逐字，用以说明「没问」之责反证「标准未公开」。"
    "限度三：单案、因果不可量化、不推测管理员动机。门禁：V68.4.4.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 354→353。"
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
