#!/usr/bin/env python3
"""008-8 claim 注册（g8-b144）：2014 年 svn→cvs exporter 退役公告 → V57.1.7.3。

新建 raw_source（SRC-rowmine:freebsd-announce.messages.855524），再插 source_chapter、
两条 evidence／claim 与对应 claim_evidence；所有 id 在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:freebsd-announce.messages.855524'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


QA = quote('script/008_8/_quote_v173_a.txt')
QB = quote('script/008_8/_quote_v173_b.txt')

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    con.execute('''INSERT INTO raw_source (source_id, namespace, source_db, source_table, local_pk, title,
        source_type, carrier, source_layer, source_date, date_precision, author, first_hand, contemporary,
        retrospective, banned_source, doubt_flag, created_at, updated_at, locator_kind, local_path,
        text_column, revision, date_start, date_end, date_certainty, date_display)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                [SRC, 'row_mine_db', 'freebsd-announce', 'messages', '855524',
                 'The base src to cvs exporter is being retired', 'mailing_list', 'mail_archive', 1,
                 '2014-05-26', 'day', 'peter at wemm.org (Peter Wemm)', True, True, False, False, False,
                 '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'db_text',
                 '03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-announce.duckdb', 'body', 1,
                 '2014-05-26', '2014-05-26', 'unknown', '2014-05-26'])
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [scmax + 1, SRC, 57, 1, '1.7.3', 'used'])
    claims = [
        (f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}',
         '2014 年 5 月公告：svn→cvs exporter 的 staging 区再度损坏；原定“尽力维持至 9.0、8.3、7.4 不再受支持”的里程碑均已过去，故将其退役。',
         QA, 'retire-reason'),
        (f'CL-RM-{cmax + 2:06d}', f'EV-SUP-{emax + 2:06d}',
         '同一公告说明最后运行已归档至 ftp.FreeBSD.org 的 CVS-archive；cvsup 镜像的 src 集合已冻结，此前移除的 ports、doc、www 集合亦存档“供考古”。',
         QB, 'archive'),
    ]
    for i, (cid, eid, ctext, q, anchor) in enumerate(claims):
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, SRC, anchor, q, 'en', ctext, 'quote', '2014-05-26', 'day', 0.9,
                     '008-8-g8-b144', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', '2014-05-26', '2014-05-26', 'day', 'L4',
                     '公告为项目官方自述；允许表述“公告称……”，禁写“必然”。',
                     'supported', '008-8-g8-b144', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     '2014-05-26', '2014-05-26', 'high', '2014-05-26'])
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
