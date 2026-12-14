# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b029：V68 11.6.4「经费条件的成文边界」。
ref 10063（activities 页）登记 claim：2014 年记「paid out $129,000 to support its activities」，
该页只记资助/开销与参与人数，不载任何「以不改变项目治理为前提」的成文经费条件。
动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b029-20261209"
SID = "SRC-ref:10063"
ANCHOR = "url:openbsdfoundation.org/activities.html#2014-finance"
QUOTE = "During 2014 the Foundation paid out $129,000 to support its activities."
CLAIM_TEXT = (
    "OpenBSD 基金会 activities 页 2014 年段只记资助规模与用途（「During 2014 the Foundation paid out $129,000 to "
    "support its activities.」及购置网络链路、开发机等），并与参与的 5 名学生一并列入年度编年；全文未见任何"
    "「资助以不改变项目治理为前提」之类的成文经费条件。经费与治理的关系，在该页只以「资助—参与」的事实并置呈现，"
    "不以条款形式写定。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10063'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10063 fulltext 逐字子串"
assert "不改变项目治理" not in real and "on condition" not in real, "原页竟含治理条件，与负结果矛盾，停止"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1

if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0, "claim id 撞号"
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
        "VALUES (?,?,?,?,'en',?,'quote','2014-01-01','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "activities 页 2014 段记资助开支 $129,000，只记资助/参与事实，无治理成文条件", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10063#2014-finance)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()