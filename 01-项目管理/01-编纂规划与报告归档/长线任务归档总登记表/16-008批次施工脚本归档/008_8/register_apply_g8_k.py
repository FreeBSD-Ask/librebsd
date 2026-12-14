#!/usr/bin/env python3
"""008-8 claim 注册（g8-b153）：NetBSD 包集合月报 → V57.1.5.3。

新建 raw_source ×2（usenet_mail 185815／186234），再插 source_chapter ×2、
两条 evidence／claim（L3）与 claim_evidence；id 均在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
US = 'usenet_mail'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


SRCS = [
    ('185815', 'Changes to the Packages Collection in February 1999', 'Alistair G. Crooks',
     '1999-03-03', 'script/008_8/_quote_v153_a.txt', 'pkg-makefile-mkconf',
     '1999 年 2 月包集合月报：pkgsrc 顶层 Makefile 支持以 /etc/mk.conf 的 *_SPECIFIC_PKGS 限定 SUBDIR，pkg_delete 增 -r 以删依赖。'),
    ('186234', 'Changes to packages collection in June 1998.', 'Alistair G. Crooks',
     '1998-07-01', 'script/008_8/_quote_v153_b.txt', 'bsd-prefs-mk',
     '1998 年 6 月包集合月报：新增 bsd.prefs.mk 以集中 /etc/mk.conf 与环境变量的纳入逻辑，并支持冲突包不互相覆盖。'),
]

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    for i, (pk, title, author, d, qf, anchor, ctext) in enumerate(SRCS):
        sid = f'SRC-rowmine:{US}.messages.{pk}'
        con.execute('''INSERT INTO raw_source (source_id, namespace, source_db, source_table, local_pk, title,
            source_type, carrier, source_layer, source_date, date_precision, author, first_hand, contemporary,
            retrospective, banned_source, doubt_flag, created_at, updated_at, locator_kind, local_path,
            text_column, revision, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [sid, 'row_mine_db', US, 'messages', pk, title, 'mailing_list', 'mail_archive', 1,
                     d, 'day', author, True, True, False, False, False,
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'db_text',
                     '03-原始史料库/11-邮件列表史料/07-usenet/duckdb/usenet_mail.duckdb', 'body', 1,
                     d, d, 'unknown', d])
        con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                    [scmax + 1 + i, sid, 57, 1, '1.5.3', 'used'])
        eid = f'EV-SUP-{emax + 1 + i:06d}'
        cid = f'CL-RM-{cmax + 1 + i:06d}'
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, sid, anchor, quote(qf), 'en', ctext, 'quote', d, 'day', 0.75,
                     '008-8-g8-b153', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', d, d, 'day', 'L3',
                     '邮件列表讨论／月报；允许表述“月报称……”，禁写“必然”。',
                     'supported', '008-8-g8-b153', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     d, d, 'medium', d])
        con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                    [cemax + 1 + i, cid, eid, 'unspecified', '2026-12-13T00:00:00'])
        print('row', i, cid, eid, sid)
    con.execute('COMMIT')
    print('COMMITTED')
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
