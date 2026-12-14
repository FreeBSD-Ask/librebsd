# -*- coding: utf-8 -*-
import duckdb
DB="04-现代研究文献/historical_claims.duckdb"
c=duckdb.connect(DB)
row=c.execute("SELECT created_by FROM claim WHERE claim_id='CL-RM-499741'").fetchone()
ev=c.execute("SELECT extracted_by,source_id FROM evidence WHERE evidence_id='EV-SUP-005699'").fetchone()
print("claim by:", row[0] if row else None, "| ev by:", ev[2-1] if ev else None, "src:", ev[1] if ev else None)
assert (row and row[0]=="supp-V68-b017-20261209"), "claim 非本批"
assert (ev and ev[0]=="supp-V68-b017-20261209"), "ev 非本批"
c.execute("DELETE FROM claim_evidence WHERE claim_id='CL-RM-499741'")
c.execute("DELETE FROM evidence WHERE evidence_id='EV-SUP-005699' AND extracted_by='supp-V68-b017-20261209'")
c.execute("DELETE FROM claim WHERE claim_id='CL-RM-499741' AND created_by='supp-V68-b017-20261209'")
print("residual claim:", c.execute("SELECT count(*) FROM claim WHERE claim_id='CL-RM-499741'").fetchone()[0])
print("residual ev:", c.execute("SELECT count(*) FROM evidence WHERE evidence_id='EV-SUP-005699'").fetchone()[0])
c.close()
