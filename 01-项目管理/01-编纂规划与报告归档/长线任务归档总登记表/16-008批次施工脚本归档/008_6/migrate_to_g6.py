# -*- coding: utf-8 -*-
"""008-6 · 迁移：主库误写 → 组输出库 _g6（plan.md 各组写本组输出库契约，对齐 008-2 的 _g2）。
- title_candidate 60 行（T317 改题五候选）→ _g6.title_candidate（建表）
- 人工判读 10 行（T301 reviewer_a/b+裁决）→ _g6.slot_assignment_g6 覆盖 judge 同名 claim
- 主库删除本批 slot_assignment 10 行 + title_candidate 60 行，恢复主库纯净
"""
import duckdb

MAIN = "04-现代研究文献/historical_claims_audit.duckdb"
G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
BT = "008-6-t317-v17c4-20261206"
BC = "008-6-t301-v17c4-20261206"

main = duckdb.connect(MAIN)
g6 = duckdb.connect(G6)

# 1) title_candidate 迁 _g6
tc_rows = main.execute("select * from title_candidate where batch=?", [BT]).fetchall()
g6.execute("""CREATE TABLE IF NOT EXISTS title_candidate (
    target_uid VARCHAR NOT NULL, candidate_no INTEGER NOT NULL, title VARCHAR NOT NULL,
    t INTEGER NOT NULL, c INTEGER NOT NULL, s INTEGER NOT NULL, d INTEGER NOT NULL, r INTEGER NOT NULL,
    selected BOOLEAN NOT NULL, reason VARCHAR, batch VARCHAR NOT NULL)""")
g6.execute("DELETE FROM title_candidate WHERE batch=?", [BT])
for r in tc_rows:
    g6.execute("INSERT INTO title_candidate VALUES (?,?,?,?,?,?,?,?,?,?,?)", list(r))
print(f"title_candidate 迁入 _g6: {len(tc_rows)} 行")

# 2) 人工判读 10 行 → _g6 覆盖
sa_rows = main.execute("select * from slot_assignment where batch=?", [BC]).fetchall()
cols = [d[0] for d in main.execute("describe slot_assignment").fetchall()]
ids = [r[0] for r in sa_rows]
if ids:
    g6.execute(f"DELETE FROM slot_assignment_g6 WHERE claim_id IN ({','.join(['?']*len(ids))})", ids)
    for r in sa_rows:
        g6.execute(f"INSERT INTO slot_assignment_g6 ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})", list(r))
print(f"人工判读覆盖 _g6: {len(sa_rows)} 行")

# 3) 主库删本批
main.execute("DELETE FROM slot_assignment WHERE batch=?", [BC])
main.execute("DELETE FROM title_candidate WHERE batch=?", [BT])
print("主库已删本批 slot_assignment 与 title_candidate")

# 校验
print("--- 校验 ---")
print("主库 slot_assignment 本批残留:", main.execute("select count(*) from slot_assignment where batch=?", [BC]).fetchone()[0])
print("主库 title_candidate 残留:", main.execute("select count(*) from title_candidate where batch=?", [BT]).fetchone()[0])
print("_g6 title_candidate:", g6.execute("select count(*) from title_candidate where batch=?", [BT]).fetchone()[0])
print("_g6 slot_assignment_g6 总行:", g6.execute("select count(*) from slot_assignment_g6").fetchone()[0])
print("_g6 人工行(reviewer_a=008-6):", g6.execute("select count(*) from slot_assignment_g6 where reviewer_a='008-6-reviewer_a'").fetchone()[0])
