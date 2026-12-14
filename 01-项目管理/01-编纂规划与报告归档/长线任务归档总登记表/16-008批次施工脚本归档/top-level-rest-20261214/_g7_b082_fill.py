#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-258'
EV1 = 'EV-DB-004012'
EV2 = 'EV-DB-004013'
TARGET = 'SS-0001194'
BATCH = '008-7-fill-v07c12-b082-20261212'

claim_text = (
    '软件史转向有纲领文本可引：Toomey 记复原第一版 Unix 兼及“技术与哲学问题”（软件考古）、Spinellis 记数据集可用于 software archaeology；'
    '三批纲领（软件考古实践报告／研究数据宣示／纪念性释出）立四条（软件为历史对象、源码为一手史料、重建为史学方法、数据为公共基础设施），'
    '并与基础设施史／平台史并置。'
)

ev1_quote = 'This article describes the evolution and features of that first edition as well as the technical and philosophical issues the project faced while restoring the software.'
ev1_fact = 'Toomey 记复原兼及技术与哲学问题。'

ev2_quote = 'The data set can be used for empirical research in software engineering, information systems, and software archaeology.'
ev2_fact = 'Spinellis 记数据集可用于 software archaeology。'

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
            "values (?, 'SRC-ref:902', 'block:1', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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