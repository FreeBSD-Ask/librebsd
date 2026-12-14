# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
cols=[r[1] for r in rc.execute("PRAGMA table_info('fulltext_blocks')").fetchall()]
print("cols:", cols)
rows=rc.execute("SELECT block_index, block_content FROM fulltext_blocks WHERE reference_id='10063' ORDER BY block_index").fetchall()
print("10063 blocks:", len(rows))
Q="participating organization in Google Summer of Code, 2014"
for bi,bc in rows:
    if Q in (bc or ""):
        print("HIT block_index=",bi," => ", bc[:160])
rc.close()
