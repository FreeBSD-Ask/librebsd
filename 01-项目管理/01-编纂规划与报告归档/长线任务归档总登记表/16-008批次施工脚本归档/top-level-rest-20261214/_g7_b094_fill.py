#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b094：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-270'
EV1 = 'EV-DB-004036'
EV2 = 'EV-DB-004037'
TARGET = 'SS-0001010'
BATCH = '008-7-fill-v07c3-b094-20261212'

claim_text = (
    'Salus 记用户组五人委员会以 proposing a set of bylaws 为职，又记 UNIX NEWS 收 MUNIX 多处理器系统文；'
    '示早期会议论文之管理类（立章程）与移植/系统类（多处理器）两端，工具类另有其例。'
)

ev1_quote = 'a committee of five people was elected ... with the purpose of proposing a set of bylaws for an organization of users of UNIX'
ev1_fact = 'Salus 记五人委员会为立用户组章程而选。'

ev2_quote = 'It also included a brief article titled “MUNIX—A Multiprocessor Unix” and a mailing list.'
ev2_fact = 'Salus 记早期 UNIX NEWS 收 MUNIX 多处理器一文。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:322'), (EV2, ev2_quote, ev2_fact, 'block:314')]:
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