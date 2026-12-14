"""【只读核查】FK 手术前置：确认 repoint 计划数 + 列出 claim_evidence/evidence 的 FK 约束。
不动任何真相库。"""
import csv
import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
CAND = "script/_008_g5/repoint_candidates.tsv"
TY = ["3778", "1575", "4012", "4022", "4070", "4224"]

# repoint 计划
plan = []
for r in csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["orig_ref"] not in ("2007", "10784"):
        continue
    cands = [c for c in r["repoint_candidates"].split(",") if c]
    ty = [c for c in cands if c in TY]
    if not ty:
        continue
    pick = next(c for c in TY if c in ty)
    plan.append((r["evidence_id"], r["orig_ref"], pick))

print("repoint 计划:", len(plan))
for p in plan:
    print("  ", p[0], p[1], "->", p[2])

con = duckdb.connect(CLAIM_DB, read_only=True)
print("\n== duckdb_constraints (claim_evidence / evidence) ==")
rows = con.execute(
    "SELECT database_name, schema_name, table_name, constraint_index, constraint_type, constraint_text "
    "FROM duckdb_constraints() WHERE table_name IN ('claim_evidence','evidence') ORDER BY table_name, constraint_index"
).fetchall()
for r in rows:
    print("  ", r)

print("\n== 21 条 evidence 当前 source_id 实测 ==")
for ev, orig, pick in plan:
    got = con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()
    print("  ", ev, "现=", got[0] if got else "缺", "拟->", "SRC-ref:" + pick)
con.close()
