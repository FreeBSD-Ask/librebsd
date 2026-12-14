"""写 changelog：T303 quote 线收官（2083 补源+003106 修，MATCH 3503）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T303 quote 线收官：MATCH 3503（QUOTE 36/34 distinct），零伪造错源"
CONTENT = (
    "敏感写（授权 A）。2083 Phoronix HAMMER2 JS 空页经 exa 渲染取文 3103 字导入→001264 转 MATCH；"
    "003106 quote 去句尾句号→MATCH（实证 UPDATE evidence.quote 不受入向 FK 拦，与 source_id 不同）。"
    "T303 累计：MATCH 3473→3503（+30：FK 手术+22/四源补源+6/quote 修+2），QUOTE_ANOMALY 66→36 行（34 distinct），LOCATOR 141。"
    "34 distinct 终局：LEGIT_ELLIPSIS_SPLICE 15/MAIL_SUBJECT_UNMATERIALIZED 5/SOURCE_EXTRACTION_ARTIFACT 4/"
    "SOURCE_TABLE_REFORMAT 4/SPLICE_PARTIAL 3/QUOTE_MINOR_PUNCT 2/SOURCE_CARD_OR_STUB 1（2112 版权书）——零伪造零错源，"
    "全属合法拼合/非散文/源瑕疵/版权不可导。T303 quote 线收官。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-08"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        dup = con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone()
        if dup:
            print("already id=", dup[0]); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("attempt", attempt, repr(e)[:100]); time.sleep(2)