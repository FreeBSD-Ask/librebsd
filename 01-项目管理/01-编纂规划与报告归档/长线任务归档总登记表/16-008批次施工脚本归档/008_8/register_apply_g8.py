#!/usr/bin/env python3
"""008-8 claim 注册试点（g8-b140）：单写事务内取号并插入四表。

claim_id 由水位锁（tag 008-8-g8-b140-register-pilot）分配为 500098；
evidence／source_chapter／claim_evidence 的 id 在事务内取 max+1，
借 DuckDB 单写者保证并发安全。失败自动回滚。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:usenet_mail.messages.186549'
QUOTE = ('This is our ninth OpenBSD release, and the eighth release which is\n'
         'available on CDROM.  Our releases have been spaced six months apart,\n'
         'and we plan to continue this timing.')

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    CLAIM_ID = f'CL-RM-{cmax + 1:06d}'
    ev = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0)+1 FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    sc = con.execute('SELECT max(id)+1 FROM source_chapter').fetchone()[0]
    ce = con.execute('SELECT max(id)+1 FROM claim_evidence').fetchone()[0]
    eid = f'EV-SUP-{ev:06d}'
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [sc, SRC, 57, 1, '1.7.5', 'used'])
    con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
        evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
        created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [eid, SRC, 'usenet:186549', QUOTE, 'en',
                 'OpenBSD 2.8 发布公告自述：这是第九个 OpenBSD 发行、第八个 CDROM 发行，发行间隔为六个月并将延续该节奏。',
                 'quote', '2000-01-01', 'day', 0.9, '008-8-g8-b140', 'checked',
                 '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked'])
    con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
        evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
        evidence_link_status, date_start, date_end, date_certainty, date_display)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [CLAIM_ID, 'OpenBSD 2.8 发布公告称其发行间隔为六个月，并计划延续该节奏（2000 年 1 月）。',
                 'FACT', '2000-01-01', '2000-01-01', 'day', 'L4',
                 '公告为项目官方自述；允许表述“公告称……”，禁写“必然”。',
                 'supported', '008-8-g8-b140', 'gate:008-8-pilot',
                 '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked',
                 '2000-01-01', '2000-01-01', 'high', '2000-01-01'])
    con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                [ce, CLAIM_ID, eid, 'unspecified', '2026-12-12T00:00:00'])
    con.execute('COMMIT')
    print('COMMITTED', eid, sc, ce)
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
