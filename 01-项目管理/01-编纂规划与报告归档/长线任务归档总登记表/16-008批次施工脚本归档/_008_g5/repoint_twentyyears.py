"""Twenty Years 簇重指计划（先只读预览）：NONE 引文原挂 2007/10784 引用卡片，候选含同著作全文副本
(1575/3778/4012/4022/4070/4224)。优先 3778(干净章节 txt)>1575(全书)>4012/4022/4070/4224。
排除异著作候选(3781 D&I/3842/3851/4039 等)。默认 dry-run，--apply 才写 evidence.source_id。"""
import csv
import sys

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
CAND = "script/_008_g5/repoint_candidates.tsv"
TY = ["3778", "1575", "4012", "4022", "4070", "4224"]  # 同一著作 Twenty Years 副本
APPLY = "--apply" in sys.argv

plan = []
for r in csv.DictReader(open(CAND, encoding="utf-8"), delimiter="\t"):
    ev = r["evidence_id"]
    orig = r["orig_ref"]
    cands = [c for c in r["repoint_candidates"].split(",") if c]
    if orig not in ("2007", "10784"):
        continue  # 只处理 Twenty Years 引用卡片
    ty = [c for c in cands if c in TY]
    if not ty:
        continue
    pick = next(c for c in TY if c in ty)
    plan.append((ev, orig, pick))

print("Twenty Years 簇可重指:", len(plan))
for p in plan:
    print(" ", p[0], p[1], "->", p[2])

if APPLY:
    con = duckdb.connect(CLAIM_DB)
    n = 0
    for ev, orig, pick in plan:
        con.execute("UPDATE evidence SET source_id=? WHERE evidence_id=?", ["SRC-ref:" + pick, ev])
        chk = con.execute("SELECT source_id FROM evidence WHERE evidence_id=?", [ev]).fetchone()
        if chk and chk[0] == "SRC-ref:" + pick:
            n += 1
    print("已重指:", n, "/", len(plan))
    con.close()
else:
    print("(dry-run；加 --apply 写 evidence.source_id)")