#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b110：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-286'
EV1 = 'EV-DB-004068'
EV2 = 'EV-DB-004069'
TARGET = 'SS-0001031'
BATCH = '008-7-fill-v07c4-b110-20261213'

claim_text = (
    'Kernighan 增补卷回顾文章引用列表引 BSTJ 1979 卷二与 CACM 1975 卷等过刊；'
    '示过刊经引用列表被后续研究回溯、数字化索引使散刊成网（避 OCR 残缺前缀与直引号，自“Seventh Edition”“Communications”起引）。'
)

ev1_quote = 'Seventh Edition, Volume 2, Bell Laboratories, Murray Hill, New Jersey, Holt, Rinehart and Winston, New York, January 1979, Section 10, pp. 157-174.'
ev1_fact = 'Kernighan 文引 BSTJ 1979 卷二过刊。'

ev2_quote = 'Communications of the ACM, Vol. 18, No. 3, 1975, pp. 151-157.'
ev2_fact = 'Kernighan 文引 CACM 1975 过刊。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:28'), (EV2, ev2_quote, ev2_fact, 'block:28')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:1646', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
            [ev, anc, quote, fact],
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()