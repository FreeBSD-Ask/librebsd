# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b005：V68 11.2.4「零参与年的否定断言」。
源 ref 10063（activities 页，复用 raw_source 已在）。claim/evidence 论 2012—2013 条目未载 GSoC（缺载证据性质）。
quote 从 content 动态提取（保逐字连续）。anchor opt2013。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b005-20261209"
SID = "SRC-ref:10063"
ANCHOR = "url:openbsdfoundation.org/activities.html#2013"
CLAIM_TEXT = (
    "据 OpenBSD 基金会 activities 页，2013 年度条目（及 2012 年度条目）仅列捐款收支、网络费、Cybera 会员、"
    "KMS（Radeon）赞助与黑客松等事项，未列 Google Summer of Code 参与；该页 GSoC 参与记载最早出现在 2014 年度条目。"
    "更早年份（≤2011）本页内容本批未取全，故“2010—2013 年全无参与”属证据不全的否定性断言，不可径直当定论。"
)

refcon = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=10063").fetchone()[0]
refcon.close()
s = "During 2013 the Foundation paid out $54,914 to support its activities."
e = "KMS for Radeon Chipsets in OpenBSD."
i0 = content.find(s); i1 = content.find(e)
assert i0 > 0 and i1 > i0, "2013 段标记未找到"
QUOTE = content[i0:i1 + len(e)]
assert "Google Summer of Code" not in QUOTE, "quote 内不应含 GSoC（缺载论须反证）"

con = duckdb.connect(DB)
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1, "raw_source SRC-ref:10063 缺失"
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
        "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,?,?,?,'linked','unknown')",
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
        [evid, SID, ANCHOR, QUOTE, "2013 年 activities 条目列财务/网络/Cybera/KMS，无 GSoC（缺载）", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d quote_len=%d" % (cid, evid, n3, len(QUOTE)))
assert (n1, n2, n3) == (1, 1, 1)
con.close()