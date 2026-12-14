# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
for evid in ['EV-SUP-005687','EV-SUP-005688']:
    rows=c.execute("SELECT ce.claim_id,cl.status,cl.evidence_level,cl.claim_text FROM claim_evidence ce JOIN claim cl ON ce.claim_id=cl.claim_id WHERE ce.evidence_id=?", [evid]).fetchall()
    for r in rows:
        print(evid,"->",r[0],"|",r[1],"|",r[2],"|",r[3][:90])
    if not rows: print(evid,"-> (no claim link)")
c.close()
