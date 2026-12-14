#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b072：13.4.4 填充落库"""
import duckdb

CLAIM = 'CL-4-249'
EV1 = 'EV-DB-003994'
EV2 = 'EV-DB-003995'
TARGET = 'SS-0001222'
BATCH = '008-7-fill-v07c13-b072-20261212'

claim_text = (
    '争议条目逐条登记备裁：六栏（争议、双方各说、所据、裁决、残余未决、出处）；'
    '以 USL 诉 BSD/386 案为例，法院两段裁决分争点（版权：驳回“分发有限未放弃”；商业秘密：未证被窃用）；'
    '法律裁决未及的史实争点留作开放，登记不等于裁决，须留复核入口。'
)

ev1_quote = (
    'The Court rejected USL\'s argument that the publication of 32V was sufficiently '
    'limited to avoid a forfeiture, and thus found that USL had not demonstrated a '
    'likelihood that it could defend its copyright.'
)
ev1_fact = '法院驳回 USL 关于 32V“分发有限未放弃”之论点。'

ev2_quote = 'The Court further ruled that USL had failed to establish that BSD/386 contained any USL trade secrets.'
ev2_fact = '法院另裁：USL 未能证明 BSD/386 含其商业秘密。'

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
            "values (?, 'SRC-ref:810', 'block:962', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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