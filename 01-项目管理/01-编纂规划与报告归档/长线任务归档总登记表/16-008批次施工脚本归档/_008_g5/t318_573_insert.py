# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b101：V68 5.7.3「两项变更的共同动因」。
为既有 claim CL-RM-500042（ref 11557）补 2 条 evidence（外部上游 + “both are clear signs”）。
动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b101-20261212"
SID = "SRC-ref:11557"

CONTENT = open("script/_008_g5/status_2016q3_clean.txt", encoding="utf-8").read()
Q1 = "We also accepted projects that have a different upstream than FreeBSD."
Q2 = "Both are clear signs that FreeBSD is growing and adapting to the wider community."
for q in (Q1, Q2):
    assert q in CONTENT, "quote 非逐字: " + q[:50]

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
cid = con.execute("SELECT claim_id FROM claim WHERE claim_text ILIKE '%well-known members of the community%not src committers%' LIMIT 1").fetchone()[0]
assert cid, "claim 未找到"
evids = []
for anchor, quote, fact in [
    ("url#different-upstream", Q1, "同批接受上游非 FreeBSD 的项目"),
    ("url#clear-signs", Q2, "报告自评：两者皆项目成长与适应更宽社区的明证"),
]:
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append(row[0]); print("已存在:", row[0]); continue
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2016-09-30','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append(evid); print("插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s links=%d" % (cid, n))
assert n == 5, n
con.close()