# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b012：V68 11.3.1「五名学生的末次人数」（Cirrus KMS，ref 10123 在库）。
claim 用 ref 10123（Leo Grange Cirrus KMS）；raw_source SRC-ref:10123 已在（academic_work）。幂等。
注：Ian Sutton（ref 11491，CL-RM-499722）留作 11.3.3 项目名目。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b012-20261209"
SID = "SRC-ref:10123"
ANCHOR = "url:google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/projects/kristaba.html"
QUOTE = ("The aim of this project is to write a new KMS driver to handle a Cirrus CLGD 5446 card, and to document the "
         "process, to make writing new KMS driver for OpenBSD easier.")
CLAIM_TEXT = (
    "2015 年 OpenBSD 基金会的 GSoC 项目之一为 Leo Grange 的“Implement KMS driver for Cirrus cards”：为 Cirrus CLGD 5446 "
    "显卡写新的 KMS 驱动并记录过程，以便 OpenBSD 更易写新 KMS 驱动，且该卡可在 QEMU 中验证；当年 5 名学生（基金会末次"
    "参与规模），此为其代表项目之一。"
)

refcon = duckdb.connect(REFDB, read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=10123").fetchone()[0]
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"

con = duckdb.connect(DB)
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1, "raw_source SRC-ref:10123 缺失"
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
        "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,?,?,?,'linked','known')",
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
        "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "Leo Grange 2015 项目：为 Cirrus CLGD 5446 写 KMS 驱动并记录过程", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10123)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()