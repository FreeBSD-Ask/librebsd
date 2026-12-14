# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b091：V68 5.4.3「转化率的自述与限度」。
ref 10112（FreeBSD GSoC 页）登记 claim：项目自述「Many of our past GSoC students have gone on to
become FreeBSD developers.」——转化率的定性自述（无人数、无年份、无口径）。
动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b091-20261211"
SID = "SRC-ref:10112"
ANCHOR = "url"
QUOTE = "Many of our past GSoC students have gone on to become FreeBSD developers."
CLAIM_TEXT = (
    "FreeBSD 项目编程之夏页自述「Many of our past GSoC students have gone on to become FreeBSD developers.」"
    "（历年编程之夏学员中有不少人后来成为 FreeBSD 开发者），把学员的后续转化列为计划价值的一项；该表述为定性"
    "自述，未给转化人数、统计年份与「开发者」的认定口径，不能据以计算转化率。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10112'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10112 fulltext 逐字子串"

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
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0, "claim id 撞号"
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','unknown')",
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
        "VALUES (?,?,?,?,'en',?,'quote','2026-01-01','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "FreeBSD GSoC 页自述历年学员不少后来成为 FreeBSD 开发者（定性，无人数与口径）", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
                [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10112#url)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()
