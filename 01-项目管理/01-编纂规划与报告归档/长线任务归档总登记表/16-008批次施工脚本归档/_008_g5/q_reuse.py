# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
# CL-RM-499186 detail
r=c.execute("SELECT claim_id,status,evidence_level,claim_text FROM claim WHERE claim_id='CL-RM-499186'").fetchone()
print("claim 499186:", r[0],"|",r[1],"|",r[2])
print("  text:", r[3])
# its evidence
ev=c.execute("SELECT evidence_id,quote,anchor FROM evidence WHERE evidence_id='EV-SUP-005155'").fetchone()
print("ev 005155:", ev[0],"|",ev[1][:70],"|",(ev[2] or "")[:40])
print("  link:", c.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-499186' AND evidence_id='EV-SUP-005155'").fetchone())
c.close()
