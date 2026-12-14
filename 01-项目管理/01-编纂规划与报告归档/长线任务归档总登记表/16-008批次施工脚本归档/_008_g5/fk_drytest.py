"""【库副本演练】验证并执行：drop claim_evidence 入向 FK → 21 条 evidence.source_id 重指 → re-add FK。
在 historical_claims 的 COPY 上跑，确认无误后才动真库。打印关键校验。绝不连真库。"""
import csv
import shutil
import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
CAND = "script/_008_g5/repoint_candidates.tsv"
TY = ["3778", "1575", "4012", "4022", "4070", "4224"]
COPY = "script/_008_g5/_fk_test.duckdb"

plan = []
for r in csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["orig_ref"] not in ("2007", "10784"):
        continue
    cands = [c for c in r["repoint_candidates"].split(",") if c]
    ty = [c for c in cands if c in TY]
    if not ty:
        continue
    plan.append((r["evidence_id"], next(c for c in TY if c in ty)))
print("repoint 计划:", len(plan))

shutil.copy(CLAIM_DB, COPY)
con = duckdb.connect(COPY)

# 关键前置：3778 ∈ raw_source ?
for sid in ("SRC-ref:3778", "SRC-ref:2007", "SRC-ref:10784"):
    got = con.execute("SELECT source_id,source_type FROM raw_source WHERE source_id=?", [sid]).fetchone()
    print("  raw_source", sid, "->", got)

# 删入向 FK
print("\n-- DROP claim_evidence evidence_id FK --")
con.execute("ALTER TABLE claim_evidence DROP CONSTRAINT claim_evidence_evidence_id_evidence_id_fkey")
after_drop = con.execute(
    "SELECT constraint_index,constraint_type,constraint_text FROM duckdb_constraints() "
    "WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY'"
).fetchall()
print("  删后 claim_evidence 剩余 FK:", after_drop)

# UPDATE
print("\n-- UPDATE evidence.source_id --")
n = 0
for ev, pick in plan:
    con.execute("UPDATE evidence SET source_id=? WHERE evidence_id=?", ["SRC-ref:" + pick, ev])
    if con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == "SRC-ref:" + pick:
        n += 1
print("  已重指:", n, "/", len(plan))

# re-add FK（原样）
print("\n-- re-add FK --")
con.execute(
    "ALTER TABLE claim_evidence ADD FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id)"
)
after_add = con.execute(
    "SELECT constraint_index,constraint_type,constraint_text FROM duckdb_constraints() "
    "WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY'"
).fetchall()
print("  re-add 后 claim_evidence FK:", after_add)

# integrity：无孤儿
orph = con.execute(
    "SELECT count(*) FROM claim_evidence ce LEFT JOIN evidence e ON e.evidence_id=ce.evidence_id "
    "WHERE e.evidence_id IS NULL"
).fetchone()[0]
print("\n孤儿 claim_evidence:", orph)
con.close()
print("\n副本演练完成（COPY 仍在 script/，待人工清理）")
