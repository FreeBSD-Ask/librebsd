#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b122：4.4.2 刊名与体例渐变 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-298'
EV1 = 'EV-DB-004092'
EV2 = 'EV-DB-004093'
TARGET = 'SS-0001039'
BATCH = '008-7-fill-v07c4-b122-20261213'

claim_text = (
    '《UNIX NEWS》1977 年 5/6 月号为末刊，1977 年 7 月起改称《;login:》；改名之因非“编辑改版”而是“律师电话”：'
    'AT&T 律师告知该组（尚无正式名）未经西电许可不得用“UNIX”，UNIX 为西电商标。“;”之名取自登录提示符——'
    '电传机 37 型以分号切入全双工、此序列写入欢迎信息而成提示符前导（Ritchie 释）。体例由油印散页而印刷册、'
    '由通告而论文、由许可圈而学会圈渐变，“功能”未改；末刊卷期有 v2n5（Salus 与本地件）与 v2n10（USENIX 重印页）两说。'
)

ev1_quote = ('The May–June 1977 issue of UNIX NEWS was its last. As of July 1977, the publication was ;login:. '
             'Mel Ferentz had been phoned by an AT&T lawyer and told that the group (it still had no name) could not use “UNIX” '
             'without permission from Western Electric.')
ev1_fact = 'Salus 记末刊、改名与 AT&T 律师电话。'

ev2_quote = ('The ; was utilitarian. During most of the early ’70s the most popular terminal was the Teletype model 37. '
             'The sequence; put it in full-duplex mode so the terminal didn’t print characters locally, but let the system echo them. '
             'So this sequence was put into the greeting message.')
ev2_fact = 'Salus 引 Ritchie 释“;”为全双工切换序列与提示符前导。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:0')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:11614', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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