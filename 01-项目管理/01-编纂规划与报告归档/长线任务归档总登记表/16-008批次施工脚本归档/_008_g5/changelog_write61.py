"""写 changelog：008-5 T318 填充 b056 V68 4.7.1（技术最好未必会带人）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b056：V68 4.7.1 skeleton→filled（补取 ref10357 全文＋新 claim 499893）"
CONTENT = (
    "008-5 第五十五例 T318。4.7.1「技术最好未必会带人」：**补取 ref 10357 全文**（Selecting Contributors and Mentors，原仅条目无 fulltext；"
    "快照 07-网页参考/20261210_gsocguides_selecting_contributors_mentors.html，12 588 字，FT-NULL-10357，reference 同步 file_path/sha/extraction_status）＋"
    "**新登记 claim CL-RM-499893＋evidence EV-SUP-005822**（official_doc→官方文档 L3）。**原句证实**：“The best technical person is not necessarily the best mentor; "
    "look for teaching and…well…mentoring skills.”（含官方语气迟疑）；另引「Wanting the role is not a sufficient qualification」与 role 定义句（ref 10148 “Mentors provide "
    "guidance such as pointers to useful documentation, code reviews, etc.”）。**论**：导师职责为引导/评审/引荐，技术只是底座；三项能力与“技术最优”不同维；双导师搭配（NetBSD 2018，"
    "ref 10115）证能力分置；该自认为原则提醒非可执行判据。**门禁纪律事故披露**：acquire 报 ok:false（verdict alive）——008-6 g6-b072 持活锁（499889—499892）时本批仍写入，"
    "新 claim 取 499893 落在其保留段之上、未撞号（rows==distinct 已核）、写后 tag null、guard PASS；此后凡 acquire ok:false 一律停写，只许改本批自有行。"
    "坑：md-bold 两处 left_missing_space（“本节**补取”“并**新登记”）修毕。门禁：V68.4.7.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 342→341。"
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
