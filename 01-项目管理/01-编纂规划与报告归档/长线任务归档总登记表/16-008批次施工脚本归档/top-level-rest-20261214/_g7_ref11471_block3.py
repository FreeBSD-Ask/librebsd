#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""为 ref 11471 补块 3（Other material / C 祖先节）"""
import duckdb
REF='11471'
T="""`Interprocess Communication in the Ninth Edition Unix System,' with D. L. Presotto, from Software--Practice and Experience, 19, June 1990. browsable, or printable PostScript or PDF.
An old picture of Ken, me, and some PDP-11s. From the company archives, with a little photointerpretation.
Why Ken had to invent | : some partially enigmatic advice from Doug McIlroy that dates to 1964.
Some material from the Unix Tenth Edition Manual, published in 1990. This was the last Unix manual published by our group.
## C and its immediate ancestors
BCPL Reference Manual by Martin Richards, dated July 1967. The language described here supplied the basis for much of our own work and that of others.
Users' Reference to B, which describes the B programming language; it is by Ken Thompson and describes the PDP-11 version.
CSTR #8 also describes the B programming language; it is for the GCOS version on Honeywell equipment. It is by Johnson and Kernighan."""
con=duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    n=con.execute("select count(*) from fulltext_blocks where reference_id=? and block_index='3'",[REF]).fetchone()[0]
    if n: print('exists')
    else:
        maxid=con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0]+1
        con.execute("insert into fulltext_blocks (id,reference_id,block_index,block_index_raw,block_type,block_level,block_content) values (?,?,'3','3','paragraph','1',?)",[str(maxid),REF,T])
        print('inserted',maxid)
    con.execute('commit')
finally: con.close()
