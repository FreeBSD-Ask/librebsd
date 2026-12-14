# -*- coding: utf-8 -*-
"""只读：查 4 条相关 claim 的 evidence 与源。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
ids = ["CL-15-2316", "CL-RM-139176", "CL-RM-196471", "CL-RM-499721"]
for cid in ids:
    print("=" * 20, cid)
    row = con.execute("SELECT claim_text, claim_type, evidence_level, status FROM claim WHERE claim_id=?", [cid]).fetchone()
    if not row:
        print("  NOT FOUND"); continue
    print("TEXT:", row[0])
    print("TYPE:", row[1], "| LVL:", row[2], "| STATUS:", row[3])
    evs = con.execute("""
        SELECT e.evidence_id, e.source_id, e.anchor, e.quote, e.evidence_kind, e.event_date, ce.role
        FROM claim_evidence ce JOIN evidence e ON ce.evidence_id=e.evidence_id
        WHERE ce.claim_id=?
    """, [cid]).fetchall()
    for e in evs:
        print("  EVID:", e[0], "| SRC:", e[1], "| ANCHOR:", e[2], "| KIND:", e[4], "| DATE:", e[5], "| ROLE:", e[6])
        print("    QUOTE:", (e[3] or "")[:400].replace("\n", " "))
con.close()
