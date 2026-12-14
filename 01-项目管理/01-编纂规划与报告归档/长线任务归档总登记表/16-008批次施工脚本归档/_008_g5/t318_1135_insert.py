# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b016：V68 11.3.5「末次参与的判定依据」。
复用 ref 11490（Bob Beck 2017 退出声明），取 "Both Ken Westerback and I..." 句（避 b007 首句）。anchor ref11490#1。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b016-20261209"
SID = "SRC-ref:11490"
ANCHOR = "url:marc.info/?l=openbsd-misc&m=149119308705465#1"
QUOTE = ("Both Ken Westerback and I organized our end of it and dealt with the google paperwork the two years we did it, "
         "Neither of us is willing to do it again")
CLAIM_TEXT = (
    "2015 年为末次参与的判定依据是三层证据链：activities 页 2015 年条目在案（有 5 名学生参与句）；activities 页 2016 年"
    "条目未见 GSoC 参与记录（缺载）；2017 年 4 月 3 日 Bob Beck 退出声明明示不再参与（点名 Ken Westerback 与其本人两年经办、"
    "均不愿再做）。三者合起来，2015 是两届中的末届，2017 退出声明为此后唯一明示不再参与的记录。"
)

refcon = duckdb.connect(REFDB, read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=11490").fetchone()[0]
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"

con = duckdb.connect(DB)
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','day','L4','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)
row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [ANCHOR, QUOTE]).fetchone()
if row:
    evid = row[0]; print("evidence 已存在:", evid)
else:
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2017-04-03','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "退出声明点名两年经办两人均不愿再做，明示不再参与", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 11490#2)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()