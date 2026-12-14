# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
for rid in ['10112','10183']:
    r=rc.execute("SELECT id,title,source_url FROM reference WHERE id=?", [rid]).fetchone()
    ft=rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("=== ref",rid,"|",r[1][:50],"| ftlen:", len(ft[0]) if ft else 0)
    if ft: print(ft[0][:700])
    print()
rc.close()
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
for sid in ['SRC-ref:10112','SRC-ref:10183']:
    print(sid,":",c.execute("SELECT source_type FROM raw_source WHERE source_id=?", [sid]).fetchone())
    rows=c.execute("SELECT evidence_id,substr(quote,1,60) FROM evidence WHERE source_id=?", [sid]).fetchall()
    print("  evidence:", len(rows))
    for r in rows[:5]: print("   ",r[0],"|",r[1])
c.close()
