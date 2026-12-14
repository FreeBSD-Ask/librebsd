#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b104：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-280'
EV1 = 'EV-DB-004056'
EV2 = 'EV-DB-004057'
TARGET = 'SS-0001021'
BATCH = '008-7-fill-v07c3-b104-20261213'

claim_text = (
    'Kernighan 记增补卷“show just enough of each tool to, convey the flavor or style”（示味不穷尽）与 troff 样本“making multiple frames of a movie”（动态样本）；'
    '示 UNIX 文档以文本样本为规范（手册页体例、工具示味写法、渐进动态演示）。'
)

ev1_quote = 'In this section, we will show just enough of each tool to, convey the flavor or style of its language.'
ev1_fact = 'Kernighan 文记增补卷以“示味”为法。'

ev2_quote = 'But since the for statement was added, many uses for it have been found, including making multiple frames of a “movie” to illustrate the evolution of a function, and making the picture in Figure 2 of the field lines of a differential equation.'
ev2_fact = 'Kernighan 文记 troff 样本以多帧“电影”示函数演化。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:2'), (EV2, ev2_quote, ev2_fact, 'block:25')]:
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