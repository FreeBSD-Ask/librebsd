"""写 changelog：008-5 T318 订正 b097 V68 5.5.5（2005 申请数例外；source_type 受控修库）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 订正 b097：V68 5.5.5 补 2005 申请数例外＋SRC-ref:10032 source_type 受控订正"
CONTENT = (
    "008-5 第九十六例 T318（订正）。写 5.6.1 溯源时发现 ref 10032（2005 官方总结页）记 “over 350 applications … 19 were "
    "selected for funding”——5.5.5（b096）原称“FreeBSD 侧连申请总数都不公布”“申请数据根本不存在”失实，故订正：2005 年为唯一"
    "申请数例外（录取率约 5.4%），其余年份仍缺；5.5.5 增 ref10032#0 块（D1，L3，CL-RM-498875），thesis/section_note/正文五处"
    "与结论同步改，exceptions 行改双 ref（ref:10165;ref:10032）。**受控修库**：SRC-ref:10032 的 source_type 原为 academic_work"
    "（迁移投影待核默认，tier_basis 自述“类型标待文献线核”），按官方页证据订正为 official_doc；影响面三处块抬头均“官方文档”"
    "（V68 1.3.2／1.6.4／5.5.5），修后补证链 FAIL 634→630。guard 前 PASS、事务断言、evidence 2 行未动。门禁：5.5.5 零 FAIL、"
    "第三十九件 FAIL 0、landing PASS、quote-glyphs 0、bold 0。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-12"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already")
            con.close()
            break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close()
        break
    except Exception as e:
        print("retry", repr(e)[:80])
        time.sleep(2)