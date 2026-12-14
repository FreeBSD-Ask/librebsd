#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""为 ref 11471 补块 2（Some material 与著作清单）"""
import duckdb
REF='11471'
T="""### Some material
Various things I've been involved with are available in HTML, PostScript or PDF. Some are papers of mine or by others, some are just interesting incunabula. They're organized by category.
## Unix papers and writings, approximately chronological
Unix Programmer's Manual, First Edition (1971) Page scan or Postscript (via OCR) of life before pipes or grep were invented.
Notes for a Unix talk circa 1972
`The Unix Time-sharing System,' the 1978 BSTJ update of the 1974 C. ACM article by me and Ken Thompson originally describing Unix: browsable, or PostScript or PDF.
`The Evolution of the Unix Time-sharing System,' an account of developments during 1968-1973. browsable, or printable PostScript or PDF.
A Memo from 1976 that proposes buying a machine to which to port Unix, and the kinds of changes that would be needed in C to make this possible. Although the memo itself is rather pro forma, it's important in Unix history.
The entire Seventh Edition Manual is available on-line, with not only the man pages but all the papers.
`Portability of C Programs and the UNIX System,' by me and Steve Johnson is available in several formats.
`A Retrospective,' from AT&T Bell Laboratories Technical Journal, 1978.
## C and its immediate ancestors
BCPL Reference Manual by Martin Richards, dated July 1967.
Users' Reference to B, which describes the B programming language; it is by Ken Thompson and describes the PDP-11 version."""
con=duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    nb=con.execute("select count(*) from fulltext_blocks where reference_id=? and block_index='2'",[REF]).fetchone()[0]
    if nb: print('exists')
    else:
        maxid=con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0]+1
        con.execute("insert into fulltext_blocks (id,reference_id,block_index,block_index_raw,block_type,block_level,block_content) values (?,?,'2','2','paragraph','1',?)",[str(maxid),REF,T])
        print('inserted',maxid)
    con.execute('commit')
finally: con.close()
