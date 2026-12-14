# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b098：V68 5.6.1「四口径并列的计数规则」。
ref 10205（FreeBSD Wiki 2024 项目页）登记 claim：当年录取 11 份提案（“This year, eleven proposal were accepted”），
属“录取”口径。ref/fulltext/block 已存在，仅登 claim+evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b098-20261212"
SID = "SRC-ref:10205"
ANCHOR = "url"
QUOTE = "This year, eleven proposal were accepted:"
CLAIM_TEXT = (
    "FreeBSD Wiki 2024 年项目页记当年录取 11 份学生提案（“This year, eleven proposal were accepted”），并列出 11 名学生、"
    "提案与导师——属逐年计数四口径中的“录取（accepted）”口径；同页不记名额、成功与申请数，故不能单取此值作当年项目总数。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10205'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10205 fulltext 逐字子串"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute(
        "SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)
row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [ANCHOR, QUOTE]).fetchone()
if row:
    evid = row[0]
    print("evidence 已存在:", evid)
else:
    me = con.execute(
        "SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2024-01-01','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "2024 录取 11 份提案（录取口径）", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10205)" % (cid, evid, n3))
assert (n1, n3) == (1, 1)
con.close()