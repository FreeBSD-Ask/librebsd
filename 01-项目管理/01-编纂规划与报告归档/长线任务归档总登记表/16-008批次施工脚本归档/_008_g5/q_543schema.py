# -*- coding: utf-8 -*-
"""只读：查 L3 claim 属性样例、max 号段、EV-SUP 编号、5.4.3 台账行。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
print("claim max CL-RM:", con.execute(
    "SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
print("evidence max EV-SUP:", con.execute(
    "SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
for cid in ["CL-RM-493998", "CL-RM-499721"]:
    r = con.execute(
        "SELECT claim_id,claim_type,time_precision,evidence_level,wording_gate,status,evidence_link_status,"
        "date_certainty,created_by,reviewed_by FROM claim WHERE claim_id=?", [cid]).fetchone()
    print(cid, "->", r)
print()
print("=== ref 10112 的已有 evidence 行 ===")
for r in con.execute(
    "SELECT evidence_id,source_id,anchor,quote,fact_text,evidence_kind FROM evidence WHERE source_id='SRC-ref:10112'").fetchall():
    print(r)
print()
print("=== 同一 quote 是否已在 evidence（Many of our past）===")
print(con.execute("SELECT count(*) FROM evidence WHERE quote ILIKE '%Many of our past GSoC%'").fetchone()[0])
con.close()
