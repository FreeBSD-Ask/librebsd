"""写 changelog：008-5 T318 填充 b098 V68 5.6.1（四口径并列规则）＋6 个 wiki ref source_type 批量订正。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b098：V68 5.6.1 skeleton→filled（四口径并列）＋6 个 wiki 年度页 ref source_type 订正"
CONTENT = (
    "008-5 第九十七例 T318。5.6.1「四口径并列的计数规则」：新 claim CL-RM-500029（ref 10205 2024 项目页“eleven proposal "
    "were accepted”，L3，D1 落块）。**四口径**：名额（granted）／录取（accepted）／成功（completed）／学生（listed），"
    "各有来源与时点；2005 19/18/10＋350 申请、2016 15/12、2019 7/6、2024 11；引用须注明口径，禁单取一值与聚合站单撑（5.6.5）。"
    "**受控修库（批量）**：6 个 FreeBSD Wiki 年度项目页 ref（10161/10163/10164/10203/10204/10205）source_type 由 academic_work"
    "（迁移投影待核默认，tier_basis 自述“类型标待文献线核”）订正为 official_doc，tier_basis 改写为与已复核 10162/10165/10108 同式；"
    "影响面仅 10205 被 5.6.1 块引用（抬头官方文档），修后补证链 635→632、1.3.2／1.6.4 亦转 PASS。门禁：5.6.1 零 FAIL、第三十九件"
    "FAIL 0、landing PASS、bold 0；quote-glyphs 有他线 V08 两文件 4 处（只披露不代改）。V68 skeleton 300→299。"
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