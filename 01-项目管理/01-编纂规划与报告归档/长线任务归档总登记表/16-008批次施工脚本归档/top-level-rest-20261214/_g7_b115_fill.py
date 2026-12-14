#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b115：4.1.3 论文经研究趋势栏入选 填充落库（源＝Salus ref810#270）"""
import duckdb

CLAIM = 'CL-4-291'
EV1 = 'EV-DB-004078'
EV2 = 'EV-DB-004079'
TARGET = 'SS-0001026'
BATCH = '008-7-fill-v07c4-b115-20261213'

claim_text = (
    'UNIX 文入选 CACM 1974 年 7 月号为“专题入选”而非“散稿投递”：该期设专题“Papers from the fourth ACM symposium '
    'on operating systems principles”（Frazer 与 Weiner 客座编辑），六篇同列（UNIX 365—375、Fuller 376—381、'
    'Bruno 等 382—387、Saltzer 388—402、Fabry 403—412、Popek 与 Goldberg 412—421），TENEX 之文不在其中；'
    'CACM 编者评 UNIX 文为“elegant”。栏目为会议—客座编—期刊编—同列文层层相扣的筛选通道，'
    '其名随刊而变（今网站归 Research and Advances 为回溯标签），非等级阶梯。'
)

ev1_quote = 'Within six months of its delivery, the number of installations had trebled.'
ev1_fact = 'Salus 记论文宣读后六个月内安装数成三倍。'

ev2_quote = ('No one remembers that TENEX paper (it wasn\'t among the half-dozen in the July G4Q/), '
             'and the CACM editorial referred to Thompson and Ritchie\'s work as “elegant.”')
ev2_fact = 'Salus 记同辑六篇中无 TENEX 文，CACM 编者评 UNIX 文为 elegant。'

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
            "values (?, 'SRC-ref:810', 'block:270', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()