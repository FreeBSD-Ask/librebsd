#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""为 ref 10777（An Oral History of Unix，TUHS 镜像页）补建 fulltext_blocks 1 块"""
import duckdb

REF = '10777'
TEXT = """An Oral History of Unix
This is a mirror of the late Mike Mahoney's project to create an oral history of Unix by interview the main players in its development. The original documents are on Mike's web site at Princeton. Someone donated a 19M audio recording which summarises the project. The audio quality is not that great. A transcript of the recording is available on Mahoney's web site and cached here also. Alexander Gromnitsky has converted all of the interviews into an e-book which is also cached here.
Al Aho | Tygert | precis | transcript
Lorinda Cherry | Seth | precis | transcript
Lorinda Cherry | Silverman | precis | transcript
Joe Condon | Knerr | precis | transcript
Stu Feldman | Spence | precis | transcript
A.G. Fraser | Brown | precis | transcript
Brian Kernighan | Spicher | precis | transcript
Doug McIlroy | Jessup | precis | transcript
Bob Morris | Aughenbaugh | precis | transcript
Sam Morgan | Wong | precis | transcript
Dennis Ritchie | Errecart | precis | transcript
Berk Tague | Chen | precis | transcript
Ken Thompson | Jones | precis | transcript
Peter Weinberger | Murray-Rust | precis | transcript
Assembling the History of Unix"""

con = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    nb = con.execute("select count(*) from fulltext_blocks where reference_id=?", [REF]).fetchone()[0]
    if nb:
        print('blocks exist', nb)
    else:
        maxid = con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0] + 1
        con.execute(
            "insert into fulltext_blocks (id, reference_id, block_index, block_index_raw, block_type, block_level, block_content) "
            "values (?, ?, '0', '0', 'paragraph', '1', ?)",
            [str(maxid), REF, TEXT],
        )
        print('block inserted', maxid)
    con.execute('commit')
finally:
    con.close()