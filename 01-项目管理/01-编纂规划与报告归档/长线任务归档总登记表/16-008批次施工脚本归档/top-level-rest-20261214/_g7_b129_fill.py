#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b129：5.1.5 人物考订需求 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-305'
EV1 = 'EV-DB-004106'
EV2 = 'EV-DB-004107'
TARGET = 'SS-0001048'
BATCH = '008-7-fill-v07c5-b129-20261213'

claim_text = (
    'Thompson 与 Ritchie 之人物研究须逐项考订：生卒与学历（三源并记，细节有歧）、职任与机构名（1967 法定名 Bell Telephone Laboratories, Inc.，'
    '1984 拆分、1996 Lucent、2006 Alcatel 合并，须系年称名）、会议与地名（1973 年会议 Turing 页作“second／Elmsford, NY”，'
    'SIGOPS 与 Salus 作“fourth／Yorktown Heights”，双歧须记）、署名与荣誉（CACM 1974 署名与致谢分；奖名／机构／年三合）。'
    '考订五步（列目／多源／标歧／判据／留待），防以今名冠昔、以异说为定、以荣誉代生平三误，主说＋异说＋待核三栏并立。'
)

ev1_quote = ('The second ACM Symposium on Operating Systems Principles was held in Elmsford, NY in 1973, and Thompson '
             'and Ritchie presented a clear and well-written paper [3] describing Unix.')
ev1_fact = 'Turing 页记第二届 SOSP 在 Elmsford, NY（与 SIGOPS 年表之 fourth/Yorktown Heights 歧）。'

ev2_quote = ('The Unix system presented in the paper was elegant and simple, providing a useful and extensible '
             'multi-user programming environment on an affordable machine.')
ev2_fact = 'Turing 页评该文所呈系统 elegant and simple。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:2'), (EV2, ev2_quote, ev2_fact, 'block:2')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:11471', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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