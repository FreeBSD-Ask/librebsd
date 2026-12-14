# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b013：V68 11.3.2「KMS 驱动的所属层位」。
复用 ref 10123（同 11.3.1），取 "DRM/KMS infrastructure...used by several BSDs, including OpenBSD" 句。
claim 论 Cirrus KMS 属内核图形栈 DRM/KMS 层，与 systembsd（ports 层）层位对照。anchor ref10123#1。幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b013-20261209"
SID = "SRC-ref:10123"
ANCHOR = "url:google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/projects/kristaba.html#1"
QUOTE = ("With the current progress done on the graphic stack on many operating systems, the DRM/KMS infrastructure "
         "is now used by several BSDs, including OpenBSD.")
CLAIM_TEXT = (
    "2015 年代表项目 Cirrus KMS 驱动属 OpenBSD 的图形栈 DRM/KMS 层：ref 10123 记 DRM/KMS 基础设施已被包括 OpenBSD 在内的"
    "多个 BSD 采用，Cirrus 项目即在该层新增 CLGD 5446 驱动；与 2014 年 systembsd（ports 层 D-Bus 垫片）相比，二者层位不同"
    "——一在图形内核显示栈、一在 ports 用户态垫片。"
)

refcon = duckdb.connect(REFDB, read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=10123").fetchone()[0]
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
        [evid, SID, ANCHOR, QUOTE, "DRM/KMS 图形栈已被多个 BSD（含 OpenBSD）采用，Cirrus 项目在该层", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10123#2)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()