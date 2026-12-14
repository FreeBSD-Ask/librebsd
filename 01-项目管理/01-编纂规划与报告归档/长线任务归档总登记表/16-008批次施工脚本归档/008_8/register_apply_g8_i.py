#!/usr/bin/env python3
"""008-8 claim 注册（g8-b151）：FreeBSD 2.2 公告的 CDROM 联系段 → V57.1.4.3。

复用 SRC-rowmine:freebsd-announce.messages.10298；新增 source_chapter 行（V57 1.4.3）、
一条 evidence／claim 与 claim_evidence；id 在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:freebsd-announce.messages.10298'
Q = open('script/008_8/_quote_v143_a.txt', encoding='utf-8', newline='').read()
Q = Q.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
assert '\r' not in Q

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [scmax + 1, SRC, 57, 1, '1.4.3', 'used'])
    cid, eid = f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}'
    ctext = '1997 年 2.2 公告列出 Walnut Creek CDROM 的邮寄地址、电话、传真与网址，为当时光盘销售渠道的编目信息。'
    con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
        evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
        created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [eid, SRC, 'vendor-address', Q, 'en', ctext, 'quote', '1997-03-16', 'day', 0.9,
                 '008-8-g8-b151', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
    con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
        evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
        evidence_link_status, date_start, date_end, date_certainty, date_display)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [cid, ctext, 'FACT', '1997-03-16', '1997-03-16', 'day', 'L4',
                 '公告为项目官方自述；允许表述“公告载……”，禁写“必然”。',
                 'supported', '008-8-g8-b151', 'gate:008-8-pilot',
                 '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                 '1997-03-16', '1997-03-16', 'high', '1997-03-16'])
    con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                [cemax + 1, cid, eid, 'unspecified', '2026-12-13T00:00:00'])
    con.execute('COMMIT')
    print('COMMITTED', cid, eid)
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
