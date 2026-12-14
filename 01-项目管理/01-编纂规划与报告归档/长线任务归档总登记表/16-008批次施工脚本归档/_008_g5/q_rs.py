# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
print("== raw_source cols ==")
print([r[1] for r in con.execute("PRAGMA table_info('raw_source')").fetchall()])
print("== example raw_source for SRC-ref:11490 ==")
r = con.execute("SELECT * FROM raw_source WHERE source_id='SRC-ref:11490'").fetchone()
cols=[x[1] for x in con.execute("PRAGMA table_info('raw_source')").fetchall()]
for c,v in zip(cols,r):
    print(" ",c,"=",repr(v)[:120])
con.close()
