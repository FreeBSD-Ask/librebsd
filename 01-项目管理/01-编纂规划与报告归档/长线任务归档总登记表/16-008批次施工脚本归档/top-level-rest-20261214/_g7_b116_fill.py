#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b116：4.1.4 该文是引文网络的枢纽 填充落库（源＝Salus ref810#550/#270）"""
import duckdb

CLAIM = 'CL-4-292'
EV1 = 'EV-DB-004080'
EV2 = 'EV-DB-004081'
TARGET = 'SS-0001027'
BATCH = '008-7-fill-v07c4-b116-20261213'

claim_text = (
    'CACM 1974 年 7 月号 UNIX 文是跨片引文网络的枢纽节点：三库计数不一（ACM DL 825／Semantic Scholar 1 574，'
    'influentialCitationCount 55／OpenAlex 1 236，2026-12-13 核）；其被引兼含定义引（UNIX 首份公开系统描述）、'
    '方法引（实现描述范式）与仪式引（背景立源），三类之别可由 influential 占比显影；'
    '该文跨操作系统研究、软件工程与系统史三片而具“桥”位，计数须多库并置、标时点、查元数据（S2 误标刊物为 BSTJ 一例）。'
)

ev1_quote = 'John Lions, at the University of New South Wales, read the article in CACM in the summer of 1974'
ev1_fact = 'Salus 记新南威尔士大学 Lions 于 1974 年夏读 CACM 之文，其后促成该校采用 UNIX。'

ev2_quote = 'The response to the paper was tremendous.'
ev2_fact = 'Salus 记该文反响热烈。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:550'), (EV2, ev2_quote, ev2_fact, 'block:270')]:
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()