# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
r=rc.execute("SELECT id,title,source_tier,source_url FROM reference WHERE id='10083'").fetchone()
print("ref:",r)
ft=rc.execute("SELECT content FROM fulltext WHERE reference_id='10083'").fetchone()
print("ft len:", len(ft[0]) if ft else 0)
if ft:
    c=ft[0]
    print("--- content head 2000 ---")
    print(c[:2000])
    print("--- has Capsicum?:", "Capsicum" in c or "capsicum" in c)
rc.close()
print("== raw_source 10083 ==")
c2=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
rs=c2.execute("SELECT source_id,source_type,source_date FROM raw_source WHERE source_id='SRC-ref:10083'").fetchone()
print(rs)
c2.close()
