#!/usr/bin/env python3
"""008-8 claim 注册（g8-b146）：FreeBSD 2.2-RELEASE 公告（1997-03-16）→ V57.1.4.1。

新建 raw_source（SRC-rowmine:freebsd-announce.messages.10298），再插 source_chapter、
两条 evidence／claim 与 claim_evidence；id 均在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:freebsd-announce.messages.10298'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


QA = quote('script/008_8/_quote_v141_a.txt')
QB = quote('script/008_8/_quote_v141_b.txt')

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    con.execute('''INSERT INTO raw_source (source_id, namespace, source_db, source_table, local_pk, title,
        source_type, carrier, source_layer, source_date, date_precision, author, first_hand, contemporary,
        retrospective, banned_source, doubt_flag, created_at, updated_at, locator_kind, local_path,
        text_column, revision, date_start, date_end, date_certainty, date_display)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [SRC, 'row_mine_db', 'freebsd-announce', 'messages', '10298',
                 'FreeBSD 2.2-RELEASE is now available from ftp.freebsd.org', 'mailing_list', 'mail_archive', 1,
                 '1997-03-16', 'day', 'Jordan K. Hubbard', True, True, False, False, False,
                 '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'db_text',
                 '03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-announce.duckdb', 'body', 1,
                 '1997-03-16', '1997-03-16', 'unknown', '1997-03-16'])
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [scmax + 1, SRC, 57, 1, '1.4.1', 'used'])
    claims = [
        (f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}',
         'FreeBSD 2.2 于 1997 年 3 月公告发布，为 2.2 分支首个正式版，此前经 ALPHA、BETA、GAMMA 测试；可由 ftp.freebsd.org 及镜像获取，亦可向 Walnut Creek CDROM 订购光盘。',
         QA, 'release'),
        (f'CL-RM-{cmax + 2:06d}', f'EV-SUP-{emax + 2:06d}',
         '同一公告称 2.2 相对 2.1.x 在功能上有较大跃升，并请读者阅读发布说明了解新特性。',
         QB, 'self-assessment'),
    ]
    for i, (cid, eid, ctext, q, anchor) in enumerate(claims):
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, SRC, anchor, q, 'en', ctext, 'quote', '1997-03-16', 'day', 0.9,
                     '008-8-g8-b146', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', '1997-03-16', '1997-03-16', 'day', 'L4',
                     '公告为项目官方自述；允许表述“公告称……”，禁写“必然”。',
                     'supported', '008-8-g8-b146', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     '1997-03-16', '1997-03-16', 'high', '1997-03-16'])
        con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                    [cemax + 1 + i, cid, eid, 'unspecified', '2026-12-13T00:00:00'])
    con.execute('COMMIT')
    print('COMMITTED', [(c[0], c[1]) for c in claims])
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
