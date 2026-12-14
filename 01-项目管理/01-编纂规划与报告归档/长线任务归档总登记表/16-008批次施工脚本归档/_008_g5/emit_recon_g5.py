"""把 reconciliation_g5.tsv（46 差异行）写入组库 source_reconciliation_g5（镜像 g9 schema）。
参数绑定；先删本批再插，幂等。"""
import csv
import datetime
import sys
import duckdb

DB = r"D:\librebsd\04-现代研究文献\historical_claims_audit_g5.duckdb"
TSV = "script/_008_g5/reconciliation_g5.tsv"
BATCH = sys.argv[1] if len(sys.argv) > 1 else "t303-g5-20261208"
CRIT = "criteria_v0_20261206"
now = datetime.datetime.now().replace(microsecond=0)

rows = []
with open(TSV, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        hm = r["hash_match"]
        hmv = True if hm == "True" else (False if hm == "False" else None)
        rows.append((r["claim_id"], r["evidence_id"], r["source_id"], r["locator_kind"],
                     r["quote_hash"], r["source_hash"], hmv, r["diff_class"],
                     int(r["quote_len"]) if r["quote_len"] else None, CRIT, BATCH, now))

con = duckdb.connect(DB)
con.execute("""CREATE TABLE IF NOT EXISTS source_reconciliation_g5(
 claim_id VARCHAR, evidence_id VARCHAR, source_id VARCHAR, locator_kind VARCHAR,
 quote_hash VARCHAR, source_hash VARCHAR, hash_match BOOLEAN, diff_class VARCHAR,
 quote_len INTEGER, criteria_ver VARCHAR, batch VARCHAR, checked_at TIMESTAMP)""")
con.execute("DELETE FROM source_reconciliation_g5 WHERE batch=?", [BATCH])
con.executemany(
    "INSERT INTO source_reconciliation_g5 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
n = con.execute("SELECT count(*) FROM source_reconciliation_g5 WHERE batch=?", [BATCH]).fetchone()[0]
dist = con.execute("SELECT diff_class,count(*) FROM source_reconciliation_g5 WHERE batch=? GROUP BY 1 ORDER BY 1", [BATCH]).fetchall()
print("inserted", n, "dist", dist)
con.close()