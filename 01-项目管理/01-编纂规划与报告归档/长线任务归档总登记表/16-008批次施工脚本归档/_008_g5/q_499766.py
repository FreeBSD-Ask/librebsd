# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("claim 499766:", c.execute("SELECT claim_id,status,created_by FROM claim WHERE claim_id='CL-RM-499766'").fetchone())
print("ev 005716:", c.execute("SELECT evidence_id,source_id,anchor FROM evidence WHERE evidence_id='EV-SUP-005716'").fetchone())
print("link:", c.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-499766'").fetchone())
# check 11.5.1 file's CID
print("max now:", c.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone())
c.close()
