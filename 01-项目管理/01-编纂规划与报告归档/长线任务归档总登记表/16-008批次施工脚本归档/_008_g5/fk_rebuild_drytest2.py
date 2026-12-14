"""【库副本演练·终版】DuckDB 2.0.1 既不能 DROP 也不能 ADD FK，FK 只能 CREATE TABLE 内联。
流程：temp 存数据 → DROP 旧表（解除入向 FK）→ 21 条 evidence.source_id 重指 → CREATE TABLE 内联
全部约束（PK/CHECK/FK→claim/FK→evidence）→ 回填 498k 行 → 删 temp。单事务，失败回滚。只在 COPY 上跑。"""
import csv
import shutil
import time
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

t0 = time.time()
con.execute("BEGIN TRANSACTION")
try:
    # 1) 数据暂存（无约束）
    con.execute("CREATE TABLE _ce_tmp AS SELECT id,claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at FROM claim_evidence")
    n_before = con.execute("SELECT count(*) FROM _ce_tmp").fetchone()[0]
    print("  暂存行数:", n_before)
    # 2) DROP 旧表 → 解除 evidence 的入向 FK
    con.execute("DROP TABLE claim_evidence")
    # 3) 重指 21 条
    n = 0
    for ev, pick in plan:
        con.execute("UPDATE evidence SET source_id=? WHERE evidence_id=?", ["SRC-ref:" + pick, ev])
        if con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == "SRC-ref:" + pick:
            n += 1
    print("  已重指:", n, "/", len(plan))
    assert n == len(plan)
    # 4) 内联全部约束重建 claim_evidence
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
    # 5) 回填
    con.execute("INSERT INTO claim_evidence SELECT id,claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at FROM _ce_tmp")
    n_after = con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0]
    print("  回填行数:", n_after, "一致:", n_after == n_before)
    assert n_after == n_before
    # 6) 删 temp
    con.execute("DROP TABLE _ce_tmp")
    # 7) 校验
    fks = con.execute("SELECT constraint_type,constraint_text FROM duckdb_constraints() WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY' ORDER BY constraint_text").fetchall()
    print("  claim_evidence FK:", fks)
    assert len(fks) == 2
    orph = con.execute("SELECT count(*) FROM claim_evidence ce LEFT JOIN evidence e ON e.evidence_id=ce.evidence_id WHERE e.evidence_id IS NULL").fetchone()[0]
    print("  孤儿:", orph); assert orph == 0
    con.execute("COMMIT")
    print("  COMMIT ok")
except Exception as e:
    con.rollback()
    print("  ROLLBACK:", repr(e)); raise
print("耗时 %.1fs" % (time.time() - t0))
con.close()
