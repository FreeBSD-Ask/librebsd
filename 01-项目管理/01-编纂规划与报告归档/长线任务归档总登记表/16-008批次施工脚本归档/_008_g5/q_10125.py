# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("ref 10125:", rc.execute("SELECT title,source_tier,format,source_url FROM reference WHERE id='10125'").fetchone())
ft=rc.execute("SELECT content FROM fulltext WHERE reference_id='10125'").fetchone()
print("ft len:", len(ft[0]) if ft else 0)
# find project list segment (how many projects listed)
if ft:
    import re
    c=ft[0]
    print("has Projects heading:", "Projects" in c)
    # print portion around Projects
    i=c.find("Projects")
    print(repr(c[i:i+500]) if i>=0 else c[:300])
rc.close()
c2=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("raw_source 10125:", c2.execute("SELECT source_type,source_date FROM raw_source WHERE source_id='SRC-ref:10125'").fetchone())
rows=c2.execute("SELECT evidence_id,anchor,quote FROM evidence WHERE source_id='SRC-ref:10125'").fetchall()
print("10125 evidence count:", len(rows))
for r in rows[:6]: print(" ",r[0],"|",(r[1] or "")[:45],"|",r[2][:45])
c2.close()
