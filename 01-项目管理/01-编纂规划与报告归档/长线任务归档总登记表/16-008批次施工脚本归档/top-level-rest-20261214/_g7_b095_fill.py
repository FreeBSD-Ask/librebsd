#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b095：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-271'
EV1 = 'EV-DB-004038'
EV2 = 'EV-DB-004039'
TARGET = 'SS-0001011'
BATCH = '008-7-fill-v07c3-b095-20261212'

claim_text = (
    'Salus 记早期邮寄名单反映 Unix 的扩散（an unannounced, unsupported operating system；名单以大学为主），'
    '又记格拉斯哥大学 Kilgour 发信筹建英国用户组；示早期会议报告人之大学主导构成。'
)

ev1_quote = 'The mailing list is fascinating as it reflects the spread of Unix—an unannounced, unsupported operating system.'
ev1_fact = 'Salus 记邮寄名单反映 Unix 的无公告、无支持式扩散。'

ev2_quote = 'On March 4, 1977, Alistair C. Kilgour of the University of Glasgow circulated a letter suggesting the formation of a UK Unix Users Group as a DECUS Special Interest Group (SIG), with interested parties meeting after the DECUS UK Annual General Meeting, Friday 15th April.'
ev2_fact = 'Salus 记格拉斯哥大学 Kilgour 发信筹建英国用户组。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:314'), (EV2, ev2_quote, ev2_fact, 'block:330')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:810', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-12 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()