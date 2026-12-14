# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
for rid in ['10191','10146']:
    r=rc.execute("SELECT id,title,source_tier,source_url FROM reference WHERE id=?", [rid]).fetchone()
    print("ref",rid,":",r[1][:60] if r else "MISSING")
    ft=rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("  ftlen:", len(ft[0]) if ft else 0)
    if ft: print("  head:", repr(ft[0][:180]))
rc.close()
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
for sid in ['SRC-ref:10191','SRC-ref:10146']:
    print(sid,":", c.execute("SELECT source_type,source_date FROM raw_source WHERE source_id=?", [sid]).fetchone())
c.close()
