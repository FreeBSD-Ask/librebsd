# -*- coding: utf-8 -*-
"""【敏感写·S3 claim 登记】008-5 T318 填充 b002：V68 11.2.1「五名学生的首年规模」。
单源 ref 10063（OpenBSD Foundation Activities 页，official_doc→官方文档；基金会自述参与规模→L4）。
幂等：按 claim_text 去重。锁 supp-V68-b002-20261209 持有。运行后 guard、lock release。"""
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
# 幂等
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    print("already present"); con.close(); raise SystemExit(0)
m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
cid = "CL-RM-%d" % (m + 1)
me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
evid = "EV-SUP-%06d" % (me + 1)
assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0] == 0
con.execute(
    "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
    "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
    "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,?,?,?,'linked','unknown')",
    [cid, CLAIM_TEXT, BY, BY, now, now])
con.execute(
    "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
    "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
    "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.9,?,'checked',?,?,'linked')",
    [evid, SID, ANCHOR, QUOTE,
     "OpenBSD 基金会 2014 年首度参与 GSoC，5 名学生。", BY, now])
con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
            [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("inserted claim=%s evidence=%s links=%d (rows=%d)" % (cid, evid, n3, n1))
assert (n1, n2, n3) == (1, 1, 1)
con.close()
