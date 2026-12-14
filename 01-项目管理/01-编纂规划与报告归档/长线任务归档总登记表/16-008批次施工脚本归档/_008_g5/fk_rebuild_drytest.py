"""【库副本演练·重建方案】DROP CONSTRAINT 不支持，改整表重建 claim_evidence：
重建为无 →evidence FK 的同构表 → 21 条 evidence.source_id 重指 → 回加 →evidence FK。
复制 498k 行、全流程在一个事务内，失败即回滚。只在 COPY 上跑。"""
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
    # 1) 建同构新表：保留 8 列、PK、role CHECK、→claim FK；**暂不带 →evidence FK**
    con.execute("""
        CREATE TABLE claim_evidence_new (
          id BIGINT,
          claim_id VARCHAR NOT NULL,
          evidence_id VARCHAR NOT NULL,
          role VARCHAR NOT NULL CHECK(role IN ('supporting','unspecified','primary','secondary')),
          strength VARCHAR,
          disposition VARCHAR,
          search_log_ref VARCHAR,
          created_at VARCHAR,
          PRIMARY KEY(claim_id, evidence_id, role),
          FOREIGN KEY (claim_id) REFERENCES claim(claim_id)
        )
    """)
    # 2) 拷数据
    con.execute("INSERT INTO claim_evidence_new SELECT id,claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at FROM claim_evidence")
    n_before = con.execute("SELECT count(*) FROM claim_evidence").fetchone()[0]
    n_new = con.execute("SELECT count(*) FROM claim_evidence_new").fetchone()[0]
    print("  行数 old/new:", n_before, n_new, "一致:", n_before == n_new)
    assert n_before == n_new, "行数不一致"
    # 3) 换表
    con.execute("DROP TABLE claim_evidence")
    con.execute("ALTER TABLE claim_evidence_new RENAME TO claim_evidence")
    # 4) 重指
    n = 0
    for ev, pick in plan:
        con.execute("UPDATE evidence SET source_id=? WHERE evidence_id=?", ["SRC-ref:" + pick, ev])
        if con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == "SRC-ref:" + pick:
            n += 1
    print("  已重指:", n, "/", len(plan))
    assert n == len(plan), "重指不全"
    # 5) 回加 →evidence FK（全表校验）
    con.execute("ALTER TABLE claim_evidence ADD FOREIGN KEY (evidence_id) REFERENCES evidence(evidence_id)")
    # 6) 校验 FK 恢复、无孤儿
    fks = con.execute("SELECT constraint_type,constraint_text FROM duckdb_constraints() WHERE table_name='claim_evidence' AND constraint_type='FOREIGN KEY'").fetchall()
    print("  回加后 FK:", fks)
    assert len(fks) == 2, "FK 数不为 2"
    orph = con.execute("SELECT count(*) FROM claim_evidence ce LEFT JOIN evidence e ON e.evidence_id=ce.evidence_id WHERE e.evidence_id IS NULL").fetchone()[0]
    print("  孤儿:", orph)
    assert orph == 0, "有孤儿"
    con.execute("COMMIT")
    print("  COMMIT ok")
except Exception as e:
    con.rollback()
    print("  ROLLBACK:", repr(e))
    raise
print("耗时 %.1fs" % (time.time() - t0))
con.close()
