# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
for sid in ['SRC-ref:11487','SRC-ref:11488','SRC-ref:11486','SRC-ref:11489']:
    r = con.execute("SELECT source_id,source_type,carrier,tier_basis,author,organization,reliability_grade FROM raw_source WHERE source_id=?", [sid]).fetchone()
    if r: print(r[0],"| st=",r[1],"| carrier=",r[2],"| grade=",r[5],"\n     tier:",r[3],"\n     author:",r[4],"| org:",r[4+1])
con.close()
print("== distinct source_type ==")
con2 = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
print([r[0] for r in con2.execute("SELECT DISTINCT source_type FROM raw_source").fetchall()])
con2.close()
