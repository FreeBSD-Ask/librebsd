# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
c=rc.execute("SELECT content FROM fulltext WHERE reference_id='11487'").fetchone()[0]
print("=== ref 11487 full (982) ===")
print(c)
rc.close()
print("\n=== evidence on 11487 ===")
c2=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
for r in c2.execute("SELECT evidence_id,anchor,substr(quote,1,60) FROM evidence WHERE source_id='SRC-ref:11487'").fetchall():
    print(" ",r[0],"|",(r[1] or "")[:40],"|",r[2])
c2.close()
