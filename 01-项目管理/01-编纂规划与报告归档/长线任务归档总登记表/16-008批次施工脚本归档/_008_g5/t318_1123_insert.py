# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b004：V68 11.2.3「不进基本系统的自述」。
源 ref 11484（同 11.2.2，openbsd-misc 2014-07-01 Ian Sutton 自述；本批用 quote2＝ports 常规审查/无特殊待遇）。
复用 raw_source SRC-ref:11484（已在）。新 claim + evidence（quote2）。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b004-20261209"
SID = "SRC-ref:11484"
ANCHOR = "url:marc.info/?l=openbsd-misc&m=140419238511371#q2"
CLAIM_TEXT = (
    "systembsd 的学生 Ian Sutton 自述，其代码仍须达到 OpenBSD ports 一贯接受的水准，"
    "不会因为自己是 GSoC 学生而获得任何特殊保证；即该工作定位在 ports 层，而非凭编程之夏身份进入基本系统。"
)
QUOTE = ("my code will still have to stand up to the usual caliber openbsd ports are subject to, "
         "there are no special guarantees because i am a gsoc student")

refcon = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=11484").fetchone()[0]
refcon.close()
assert QUOTE in content, "quote2 非 content 逐字子串"

con = duckdb.connect(DB)
# raw_source 须已在（b003 建）；不存在则报
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1, "raw_source SRC-ref:11484 缺失"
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
        "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "学生自述代码受 ports 常规审查、无 GSoC 学生特殊待遇", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()