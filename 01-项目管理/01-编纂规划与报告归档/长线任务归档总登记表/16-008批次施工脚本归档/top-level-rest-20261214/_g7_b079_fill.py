#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-255'
EV1 = 'EV-DB-004006'
EV2 = 'EV-DB-004007'
TARGET = 'SS-0001191'
BATCH = '008-7-fill-v07c12-b079-20261212'

claim_text = (
    '计量结论须受解释限度约束：Spinellis 数据集缺 2BSD／System III／Solaris／OpenBSD 等支线、多人作品仅记首位作者、'
    '同人多名、git blame 止于 CVS→SVN 转换点；故计量结论须带限定语（据现存语料／按元数据／未合并同人／转换后可知），'
    '以区间代点估计，并分描述档与解释档。'
)

ev1_quote = 'Numerous evolution branches, such as the Second Research Edition, 2BSD, System III, Solaris, and OpenBSD, are missing, because they appear to have been permanently lost, or due to licensing restrictions or lack of time to import them.'
ev1_fact = 'Spinellis 记支线缺失。'

ev2_quote = 'In software developed by multiple authors, such as awk, only the first author is identified in the commit metadata.'
ev2_fact = 'Spinellis 记多人作品仅记首位作者。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact in [(EV1, ev1_quote, ev1_fact), (EV2, ev2_quote, ev2_fact)]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:902', 'block:41', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
            [ev, quote, fact],
        )
    base = con.execute("select coalesce(max(id),0) from claim_evidence").fetchone()[0]
    for i, ev in enumerate([EV1, EV2], start=1):
        con.execute(
            "insert into claim_evidence (id, claim_id, evidence_id, role, strength, created_at) "
            "values (?, ?, ?, 'supporting', 'strong', now())",
            [base + i, CLAIM, ev],
        )
    con.execute('commit')
    print('claims db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()

con = duckdb.connect('04-现代研究文献/historical_claims_audit.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into fill_link (claim_id, target_uid, block_no, filled, link_ver, batch, audit_stamp) "
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-12 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()