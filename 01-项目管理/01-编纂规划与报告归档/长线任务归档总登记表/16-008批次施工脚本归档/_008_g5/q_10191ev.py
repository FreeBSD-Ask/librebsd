# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
rows=c.execute("SELECT evidence_id,anchor,quote FROM evidence WHERE source_id='SRC-ref:10191'").fetchall()
print("10191 evidence count:", len(rows))
for r in rows: print(" ",r[0],"|",(r[1] or "")[:45],"|",r[2][:55])
# claims linked
for r in rows:
    cl=c.execute("SELECT ce.claim_id,cl.status,cl.evidence_level,cl.claim_text FROM claim_evidence ce JOIN claim cl ON ce.claim_id=cl.claim_id WHERE ce.evidence_id=?", [r[0]]).fetchall()
    for x in cl: print("   ->",x[0],"|",x[1],"|",x[3][:70])
c.close()
