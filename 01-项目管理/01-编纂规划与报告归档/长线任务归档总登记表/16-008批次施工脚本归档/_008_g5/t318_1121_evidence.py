# -*- coding: utf-8 -*-
"""补插 11.2.1 的 evidence+link（claim 已由 t318_1121_insert 插入）。幂等。"""
import datetime
import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b002-20261209"
CLAIM_TEXT = ("OpenBSD 基金会在 Google Summer of Code 2014 年作为参与组织（participating organization）"
              "首度参加编程之夏，当年有 5 名 participating students。")
QUOTE = "The foundation was a participating organization in Google Summer of Code, 2014, with 5 participating students."
ANCHOR = "url:openbsdfoundation.org/activities.html"
SID = "SRC-ref:10063"

con = duckdb.connect(DB)
row = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()
assert row, "claim 不存在"
cid = row[0]
if con.execute("SELECT count(*) FROM evidence WHERE anchor=? AND quote=?", [ANCHOR, QUOTE]).fetchone()[0]:
    print("evidence already present"); con.close(); raise SystemExit(0)
me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
evid = "EV-SUP-%06d" % (me + 1)
con.execute(
    "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
    "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
    "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.9,?,'checked',?,?,'linked')",
    [evid, SID, ANCHOR, QUOTE,
     "OpenBSD 基金会 2014 年首度参与 GSoC，5 名学生。", BY, now, now])
con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
            [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("claim=%s evidence=%s links=%d" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()
