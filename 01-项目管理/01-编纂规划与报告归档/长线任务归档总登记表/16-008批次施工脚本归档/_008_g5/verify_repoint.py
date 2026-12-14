"""术后核验：21 条重指 evidence 是否已全部移出 QUOTE_ANOMALY（新批应 0 命中）；打印两批对比。"""
import csv
import duckdb

DB = r"D:\librebsd\04-现代研究文献\historical_claims_audit_g5.duckdb"
CAND = "script/_008_g5/repoint_candidates.tsv"
TY = ["3778", "1575", "4012", "4022", "4070", "4224"]

ids = []
for r in csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["orig_ref"] in ("2007", "10784"):
        cands = [c for c in r["repoint_candidates"].split(",") if c]
        if [c for c in cands if c in TY]:
            ids.append(r["evidence_id"])

con = duckdb.connect(DB, read_only=True)
q = ",".join("'" + i + "'" for i in ids)
print("== 新批中 21 条重指 evidence 的 diff_class ==")
rows = con.execute(f"SELECT evidence_id,diff_class FROM source_reconciliation_g5 WHERE batch='t303-g5-repoint-20261208' AND evidence_id IN ({q})").fetchall()
print("  仍在差异批的:", rows if rows else "无（全部转 MATCH）")
for b in ("t303-g5-20261208", "t303-g5-repoint-20261208"):
    d = con.execute("SELECT diff_class,count(*) FROM source_reconciliation_g5 WHERE batch=? GROUP BY 1 ORDER BY 1", [b]).fetchall()
    print(" ", b, d)
con.close()
