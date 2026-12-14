#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""为 ref 11471（Dennis M. Ritchie 主页，Nokia Bell Labs）补建 fulltext_blocks 2 块"""
import duckdb

REF = '11471'

B0 = """## In Memoriam
Dennis died in early October, 2011. This is a note from his sister and brothers:
As Dennis's siblings, Lynn, John, and Bill Ritchie--on behalf of the entire Ritchie family--we wanted to convey to all of you how deeply moved, astonished, and appreciative we are of the loving tributes to Dennis that we have been reading. We can confirm what we keep hearing again and again:
Dennis was an unfailingly kind, sweet, unassuming, and generous brother--and of course a complete geek. He had a hilariously dry sense of humor, and a keen appreciation for life's absurdities--though his world view was entirely devoid of cynicism or mean-spiritedness.
We are terribly sad to have lost him, but touched beyond words to realize what a mark he made on the world, and how well his gentle personality--beyond his accomplishments--seems to be understood.
Lynn, John, and Bill Ritchie"""

B1 = """## History
For many years, I worked in the Computing Sciences Research Center of Bell Labs. On October 2005, a reorganization redistributed this group, and I'm now with the center called by the slightly ungainly name of Convergence, Software and Computer Science Laboratory (but still in the same office). This experience has been more varied than it might seem; here's some of the history:
When I joined in 1967, Bell Labs was a corporation jointly owned by American Telephone and Telegraph Company and its subsidiary Western Electric. Its official name was Bell Telephone Laboratories, Incorporated.
In 1984, AT&T, under a negotiated consent decree, divested the local telephone companies it had owned and in the process gave up the Bell logo and the Bell name except in connection with Bell Laboratories. Bell Telephone Laboratories Inc. was dissolved as a corporation and became an integrated unit of AT&T.
In 1996, AT&T (this time voluntarily) spun off its systems and technology organizations into Lucent Technologies, while AT&T kept the services business. Bell Labs stayed mostly with Lucent, though some of our colleagues helped form a new AT&T labs.
Lucent and Alcatel merged as of Dec 1, 2006. Another new name and logo! and still the same office."""

con = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    nb = con.execute("select count(*) from fulltext_blocks where reference_id=?", [REF]).fetchone()[0]
    if nb:
        print('blocks exist', nb)
    else:
        maxid = con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0]
        for bi, txt in [(0, B0), (1, B1)]:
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