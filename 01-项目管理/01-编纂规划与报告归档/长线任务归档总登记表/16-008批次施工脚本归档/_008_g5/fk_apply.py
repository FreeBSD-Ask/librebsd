"""【敏感写·ykla 2026-12-08 授权】真库 FK 手术：重指 21 条 Twenty Years 引文 2007/10784→3778。
DuckDB 2.0.1 不能 DROP/ADD FK，须整表重建 claim_evidence（纯子表，无反向引用）。
流程（单事务，失败全回滚）：temp 存数据 → DROP 旧表 → 21 条 UPDATE evidence.source_id →
CREATE TABLE 内联全部约束（PK/CHECK/FK→claim/FK→evidence）→ 回填 498k → 删 temp → 校验 → COMMIT。
默认 dry-run（只打印计划）；--apply 才连真库写。写前已跑 guard PASS、19:51 备份已验证。"""
import csv
import sys
import time

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
CAND = "script/_008_g5/repoint_candidates.tsv"
TY = ["3778", "1575", "4012", "4022", "4070", "4224"]
APPLY = "--apply" in sys.argv

plan = []
for r in csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"):
    if r["orig_ref"] not in ("2007", "10784"):
        continue
    cands = [c for c in r["repoint_candidates"].split(",") if c]
    ty = [c for c in cands if c in TY]
    if not ty:
        continue
    plan.append((r["evidence_id"], r["orig_ref"], next(c for c in TY if c in ty)))
print("重指计划:", len(plan))
for ev, orig, pick in plan:
    print("  ", ev, orig, "->", pick)

if not APPLY:
    print("\n(dry-run；加 --apply 才写真库)")
    sys.exit(0)

con = duckdb.connect(CLAIM_DB)
t0 = time.time()
print("\n== 术前指纹 ==")
print("  claim_evidence:", con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0])
print("  evidence:", con.execute("SELECT count(*) FROM evidence").fetchone()[0])
print("  claim:", con.execute("SELECT count(*) FROM claim").fetchone()[0])

con.execute("BEGIN TRANSACTION")
try:
    con.execute("CREATE TABLE _ce_tmp AS SELECT id,claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at FROM claim_evidence")
    n_before = con.execute("SELECT count(*) FROM _ce_tmp").fetchone()[0]
    con.execute("DROP TABLE claim_evidence")
    n = 0
    for ev, orig, pick in plan:
        con.execute("UPDATE evidence SET source_id=? WHERE evidence_id=?", ["SRC-ref:" + pick, ev])
        if con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == "SRC-ref:" + pick:
            n += 1
    print("  已重指:", n, "/", len(plan))
    assert n == len(plan), "重指不全"
    con.execute("""
        CREATE TABLE claim_evidence (
          id BIGINT,
          claim_id VARCHAR NOT NULL,
          evidence_id VARCHAR NOT NULL,
          role VARCHAR NOT NULL CHECK(role IN ('supporting','unspecified','primary','secondary')),
          strength VARCHAR,
          disposition VARCHAR,
          search_log_ref VARCHAR,
          created_at VARCHAR,
          PRIMARY KEY(claim_id, evidence_id, role),
          FOREIGN KEY (claim_id) REFERENCES claim(claim_id),
          FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id)
        )
    """)
    con.execute("INSERT INTO claim_evidence SELECT id,claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at FROM _ce_tmp")
    n_after = con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0]
    assert n_after == n_before, "回填行数不一致 %s vs %s" % (n_after, n_before)
    con.execute("DROP TABLE _ce_tmp")
    fks = con.execute("SELECT constraint_text FROM duckdb_constraints() WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY'").fetchall()
    assert len(fks) == 2, "FK 数=%d" % len(fks)
    orph = con.execute("SELECT count(*) FROM claim_evidence ce LEFT JOIN evidence e ON e.evidence_id=ce.evidence_id WHERE e.evidence_id IS NULL").fetchone()[0]
    assert orph == 0, "孤儿 %d" % orph
    con.execute("COMMIT")
    print("  COMMIT ok")
except Exception as e:
    con.rollback()
    print("  ROLLBACK:", repr(e))
    raise

print("\n== 术后指纹 ==")
print("  claim_evidence:", con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0], "(术前", n_before, ")")
print("  evidence:", con.execute("SELECT count(*) FROM evidence").fetchone()[0])
print("  FK:", con.execute("SELECT constraint_text FROM duckdb_constraints() WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY' ORDER BY constraint_text").fetchall())
print("  21 条 source_id 校验:", con.execute(
    "SELECT count(*) FROM evidence WHERE evidence_id IN (%s) AND source_id='SRC-ref:3778'" % ",".join("'" + ev + "'" for ev, _, _ in plan)
).fetchone()[0], "/", len(plan))
con.close()
print("耗时 %.1fs" % (time.time() - t0))
