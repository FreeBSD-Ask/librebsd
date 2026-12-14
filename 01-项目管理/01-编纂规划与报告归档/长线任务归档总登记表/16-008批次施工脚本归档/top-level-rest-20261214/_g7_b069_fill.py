#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b069：13.4.1 填充落库"""
import duckdb

CLAIM = 'CL-4-246'
EV1 = 'EV-DB-003988'
EV2 = 'EV-DB-003989'
TARGET = 'SS-0001219'
BATCH = '008-7-fill-v07c13-b069-20261212'

claim_text = (
    '比较边界由文献可得性划定：Multics 侧文书丰（3 000 页 SPM 经严格评审、Van Vleck 回忆、'
    '在运机器清单、影响名单）而 TSS／TOPS 稀；富侧偏重、稀侧沉默、边界漂移三后果须声明；'
    '并立列系／列凭／定档三步，沿后代系统反推以补稀薄侧，边界判定须带日期与凭据标准。'
)

ev1_quote = (
    "While waiting for the PL/I compiler to become available, the team wrote the Multics "
    "System Programmer's Manual. It ran about 3,000 pages; every section went through serious "
    "review and many sections were rewritten or deeply revised several times."
)
ev1_fact = 'Salus 记 Multics 侧文书丰：SPM 3,000 页经严格评审。'

ev2_quote = (
    "Multics' importance was in its lasting effect. Honeywell purchased GE's computer business, "
    "but its GCOS 6 operating system, Prime's Primos, Stratus' VOS, and Apollo's Domain were "
    "strongly influenced by the Multics system, as were TENEX, created at BBN, and TOPS-20."
)
ev2_fact = 'Salus 记 Multics 影响及于 GCOS 6／Primos／VOS／Domain／TENEX／TOPS-20。'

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
            "values (?, 'SRC-ref:810', 'block:162', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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