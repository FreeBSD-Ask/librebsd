# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
rows=c.execute("SELECT ce.claim_id,cl.status,cl.evidence_level,cl.claim_text FROM claim_evidence ce JOIN claim cl ON ce.claim_id=cl.claim_id WHERE ce.evidence_id='EV-SUP-005658'").fetchall()
for r in rows:
    print("claim:",r[0],"| status:",r[1],"| lv:",r[2])
    print("  text:",r[3][:120])
c.close()
