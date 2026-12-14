# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
Q="The foundation was a participating organization in Google Summer of Code, 2014, with 5 participating students."
print("existing evidence for this quote:", c.execute("SELECT evidence_id,source_id FROM evidence WHERE quote=?", [Q]).fetchall())
# also anchor url:openbsdfoundation.org/activities.html
rows=c.execute("SELECT evidence_id,anchor,quote FROM evidence WHERE source_id='SRC-ref:10063'").fetchall()
print("all 10063 evidence count:", len(rows))
for r in rows: print(" ", r[0], "|", (r[1] or "")[:60], "|", r[2][:50])
c.close()
