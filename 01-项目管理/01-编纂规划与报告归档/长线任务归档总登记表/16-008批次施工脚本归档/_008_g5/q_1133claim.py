# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
# claims mentioning 缺载 / 5项 / 落实 for 2015
rows=c.execute("SELECT claim_id,claim_text FROM claim WHERE claim_text LIKE '%缺载%' AND claim_text LIKE '%2015%' LIMIT 20").fetchall()
print("2015缺载 claims:", len(rows))
for r in rows: print(" ",r[0],"|",r[1][:80])
c.close()
