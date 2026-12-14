# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
for cid in ['CL-RM-499726','CL-RM-499727','CL-RM-499743']:
    r=c.execute("SELECT claim_id,created_by FROM claim WHERE claim_id=?", [cid]).fetchone()
    print(r)
c.close()
