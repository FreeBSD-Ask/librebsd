# -*- coding: utf-8 -*-
"""只读：查 CL-RM-105091（committer 不活跃/到期）与 CL-RM-105073 的源。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
for cid in ["CL-RM-105091", "CL-RM-105073", "CL-RM-097586"]:
    print("=" * 20, cid)
    r = con.execute("SELECT claim_text, claim_type, evidence_level, status FROM claim WHERE claim_id=?", [cid]).fetchone()
    print("TEXT:", r[0])
    print("TYPE:", r[1], "LVL:", r[2], "STATUS:", r[3])
    for e in con.execute("""
        SELECT e.evidence_id, e.source_id, e.anchor, e.quote, e.event_date
        FROM claim_evidence ce JOIN evidence e ON ce.evidence_id=e.evidence_id WHERE ce.claim_id=?
    """, [cid]).fetchall():
        print("  EV:", e[0], "| SRC:", e[1], "| ANCHOR:", e[2], "| DATE:", e[4])
        print("    Q:", (e[3] or "")[:400].replace("\n", " "))
con.close()