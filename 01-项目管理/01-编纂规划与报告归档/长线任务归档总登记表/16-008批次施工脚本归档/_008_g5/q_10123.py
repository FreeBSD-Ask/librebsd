# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("ref 10123:", rc.execute("SELECT title,source_tier,format,source_url FROM reference WHERE id='10123'").fetchone())
ft=rc.execute("SELECT content FROM fulltext WHERE reference_id='10123'").fetchone()
print("ft len:", len(ft[0]) if ft else 0)
if ft: print(ft[0][:900])
rc.close()
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("raw_source 10123:", c.execute("SELECT source_type,source_date FROM raw_source WHERE source_id='SRC-ref:10123'").fetchone())
print("all 10123 evidence:")
for r in c.execute("SELECT evidence_id,anchor,quote,event_date FROM evidence WHERE source_id='SRC-ref:10123'").fetchall():
    print(" ",r[0],"|",(r[1] or "")[:40],"|",r[2][:45],"|",r[3])
c.close()
