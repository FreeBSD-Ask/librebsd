# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b010：V68 11.1.4「两度参与的规模数值」。
复用 ref 10063（activities 页），取 2015 年句（2014 句已用于 11.2.1）。claim：两届各 5 人、规模持平。
anchor #2015 避同锚。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b010-20261209"
SID = "SRC-ref:10063"
ANCHOR = "url:openbsdfoundation.org/activities.html#2015"
QUOTE = "The foundation was a participating organization in Google Summer of Code, 2015, with 5 participating students."
CLAIM_TEXT = (
    "OpenBSD 基金会两度参与编程之夏的规模数值一致：activities 页记 2014 年“with 5 participating students”、"
    "2015 年同样“with 5 participating students”；两届各 5 名学生，规模未随年份扩大。"
)

refcon = duckdb.connect(REFDB, read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=10063").fetchone()[0]
refcon.close()
assert QUOTE in content, "2015 句非 content 逐字子串"
# 确认 2014 句也在（两届对照）
assert "participating organization in Google Summer of Code, 2014, with 5 participating students." in content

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
        [evid, SID, ANCHOR, QUOTE, "2015 年亦为 5 名学生，与 2014 持平", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()