# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b015：V68 11.3.4「基金会记录的时点」。
复用 ref 10063（activities 页），取 2015 段财务句（新 quote，避 11.1.4 的 GSoC 句）。claim 论年度编年著录时点。anchor #2015fin。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b015-20261209"
SID = "SRC-ref:10063"
ANCHOR = "url:openbsdfoundation.org/activities.html#2015fin"
QUOTE = "During 2015 the Foundation paid out $240,000 to support its activities."
CLAIM_TEXT = (
    "OpenBSD 基金会 activities 页 2015 年度条目以年度编年体例著录：先列当年筹款与支出（如“paid out $240,000 to support "
    "its activities”），再列硬件资助、GSoC 参与等事项；GSoC 参与句即嵌于这一年度回溯编年里，属可核的官方年度记录，"
    "其记录时点为年度性著录（非逐日实录），晚于参与发生之时点。"
)

refcon = duckdb.connect(REFDB, read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=10063").fetchone()[0]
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
        [evid, SID, ANCHOR, QUOTE, "2015 年度条目先列财务支出，GSoC 句嵌于年度编年（回溯著录）", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10063 2015 段)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()