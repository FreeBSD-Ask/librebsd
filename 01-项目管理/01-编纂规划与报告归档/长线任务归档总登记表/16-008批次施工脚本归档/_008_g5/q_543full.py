# -*- coding: utf-8 -*-
"""只读：ref 11490 全文 + references 列名 + 检索 FreeBSD GSoC 页（10112）。"""
import duckdb

rc = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
print("REFS COLS:", [r[0] for r in rc.execute("DESCRIBE \"references\"").fetchall()])
print()
print("=== ref 11490 content ===")
print(rc.execute("SELECT content FROM fulltext WHERE reference_id='11490'").fetchone()[0])
print()
print("=== ref 10112 content (len) ===")
r = rc.execute("SELECT LENGTH(COALESCE(content,'')) FROM fulltext WHERE reference_id='10112'").fetchone()
print(r)
rc.close()

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
print("=== claim 库中 BSDCan '19 / 33 人相关其他 claim ===")
rows = con.execute("""
SELECT claim_id, evidence_level, SUBSTR(claim_text,1,200)
FROM claim WHERE claim_text ILIKE '%33 人%' OR claim_text ILIKE '%funnel%'
ORDER BY claim_id
""").fetchall()
for r in rows:
    print(r[0], "|", r[1], "|", r[2].replace("\n", " "))
con.close()
