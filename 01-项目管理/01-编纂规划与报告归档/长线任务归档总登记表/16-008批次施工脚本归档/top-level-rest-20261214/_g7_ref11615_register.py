#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""登记 ref 11615（ACM A.M. Turing Award 1983 Ritchie 页）并补建块"""
import duckdb

REF = '11615'
URL = 'https://amturing.acm.org/award_winners/ritchie_1506389.cfm'
TITLE = 'Dennis M. Ritchie — A.M. Turing Award Laureate（1983，官方页）'

B0 = """# Dennis M. Ritchie  United States – 1983  CITATION
With Ken Thompson, for their development of generic operating systems theory and specifically for the implementation of the UNIX operating system."""

B1 = """In 1969 Bell Labs withdrew from the Multics project. The Computing Sciences Research group members searched for other projects, and in particular for a computing environment with an on-line community that avoided the "big system mentality." Unix was to provide such an environment. Ritchie wrote: "It began in 1969 when Ken Thompson discovered a little-used PDP-7 computer and set out to fashion a computing environment that he liked. Thompson wrote the first version of Unix for a Digital Equipment Corporation PDP-7 in a month, using a cross-assembler that ran on GECOS." """

B2 = """The second ACM Symposium on Operating Systems Principles was held in Elmsford, NY in 1973, and Thompson and Ritchie presented a clear and well-written paper [3] describing Unix. The Unix system presented in the paper was elegant and simple, providing a useful and extensible multi-user programming environment on an affordable machine."""

con = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    n = con.execute("select count(*) from reference where id=?", [REF]).fetchone()[0]
    if not n:
        con.execute(
            "insert into reference (id, title, author, year, publisher, format, language, source_url, "
            "ocr_status, extraction_status, created_at, updated_at) "
            "values (?, ?, 'ACM', 2026, 'Association for Computing Machinery', 'web', 'en', ?, 'not_extracted', 'blocks', now(), now())",
            [REF, TITLE, URL],
        )
    nb = con.execute("select count(*) from fulltext_blocks where reference_id=?", [REF]).fetchone()[0]
    if not nb:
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
    n = con.execute("select count(*) from raw_source where source_id='SRC-ref:11615'").fetchone()[0]
    if not n:
        con.execute(
            "insert into raw_source (source_id, namespace, source_db, source_table, local_pk, title, source_type, "
            "carrier, source_layer, tier_basis, provenance_url, acquired_at, acquisition_method, reliability_grade, "
            "reliability_rationale, legacy_status, locator_kind, local_path, text_column, created_at, updated_at) "
            "values ('SRC-ref:11615', 'ref', '04-现代研究文献/05-参考文献全文数据库/references_fulltext.db', "
            "'references', ?, ?, 'official_doc', 'web', 3, 'primary_authoritative（ACM 图灵奖官方页）', "
            "?, '2026-12-13', 'web_supplement', 'A', '授奖机构自己的奖页，citation 为官方定性原文', 'web_supplement', "
            "'db_fulltext', '04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb', 'content', now(), now())",
            [REF, TITLE, URL],
        )
    con.execute('commit')
    print('raw_source ok')
finally:
    con.close()