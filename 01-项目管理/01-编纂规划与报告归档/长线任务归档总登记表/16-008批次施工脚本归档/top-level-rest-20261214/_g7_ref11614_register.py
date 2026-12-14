#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""登记 ref 11614（Salus《HISTORY: Workshops and Publications》，;login: 2015-10，USENIX 官方 PDF）并补建块"""
import duckdb

REF = '11614'
URL = 'https://files.usenix.org/s3fs-public/cdn/login_oct15_10_salus.pdf'
TITLE = 'HISTORY: Workshops and Publications（Salus；;login: 2015-10，40(5)）'

B0 = """HISTORY Workshops and Publications PETER H. SALUS
A Digression on ;login: and on Manuals The May–June 1977 issue of UNIX NEWS was its last. As of July 1977, the publication was ;login:. Mel Ferentz had been phoned by an AT&T lawyer and told that the group (it still had no name) could not use “UNIX” without permission from Western Electric. At a meeting at Columbia’s College of Physicians and Surgeons (May 24–27, 1978) a committee was set up to propose bylaws for an organization. Margaret Law, then at Harvard and Radcliffe, coined the name USENIX. UNIX NEWS was succeeded by ;login:. As Dennis Ritchie explained, “The ; was utilitarian. During most of the early ’70s the most popular terminal was the Teletype model 37. The sequence; put it in full-duplex mode so the terminal didn’t print characters locally, but let the system echo them. So this sequence was put into the greeting message.”"""

B1 = """UNIX News, volume 2, number 5, published in June 1977 by Professor Melvin Ferentz of Brooklyn College of CUNY, was the last issue of the newsletter under that title. In July 1977, the first issue of ;login: The UNIX Newsletter, appeared."""

B2 = """UNIX News, July 20, 1975 This mailing is the first “permanent” issue of the UNIX NEWS. As previously announced, this will be a bimonthly, mailed at the end of each odd month. ... The original letter went to approximately 76 people, all but 6 of whom responded. Subsequent letters recently went to 20 new installations and, to date the mailing list contains 37 names."""

con = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    n = con.execute("select count(*) from reference where id=?", [REF]).fetchone()[0]
    if n:
        print('ref exists, skip insert')
    else:
        con.execute(
            "insert into reference (id, title, author, year, publisher, format, language, source_url, "
            "ocr_status, extraction_status, created_at, updated_at) "
            "values (?, ?, 'Salus P H', 2015, 'USENIX Association', 'web', 'en', ?, 'not_extracted', 'blocks', now(), now())",
            [REF, TITLE, URL],
        )
    nb = con.execute("select count(*) from fulltext_blocks where reference_id=?", [REF]).fetchone()[0]
    if nb:
        print('blocks exist, skip', nb)
    else:
        maxid = con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0]
        for bi, txt in [(0, B0), (1, B1), (2, B2)]:
            maxid += 1
            con.execute(
                "insert into fulltext_blocks (id, reference_id, block_index, block_index_raw, block_type, block_level, block_content) "
                "values (?, ?, ?, ?, 'paragraph', '1', ?)",
                [str(maxid), REF, str(bi), str(bi), txt],
            )
        print('blocks inserted, last id', maxid)
    con.execute('commit')
finally:
    con.close()

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    n = con.execute("select count(*) from raw_source where source_id='SRC-ref:11614'").fetchone()[0]
    if n:
        print('raw_source exists')
    else:
        con.execute(
            "insert into raw_source (source_id, namespace, source_db, source_table, local_pk, title, source_type, "
            "carrier, source_layer, tier_basis, provenance_url, acquired_at, acquisition_method, reliability_grade, "
            "reliability_rationale, legacy_status, locator_kind, local_path, text_column, created_at, updated_at) "
            "values ('SRC-ref:11614', 'ref', '04-现代研究文献/05-参考文献全文数据库/references_fulltext.db', "
            "'references', ?, ?, 'academic_work', 'web', 3, 'secondary_authoritative（Salus 史学专栏，USENIX 官方刊）', "
            "?, '2026-12-13', 'web_supplement', 'B', 'Salus 据一手与访谈，然为二次叙述；须与原件交叉', 'web_supplement', "
            "'db_fulltext', '04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb', 'content', now(), now())",
            [REF, TITLE, URL],
        )
    con.execute('commit')
    print('raw_source ok')
finally:
    con.close()