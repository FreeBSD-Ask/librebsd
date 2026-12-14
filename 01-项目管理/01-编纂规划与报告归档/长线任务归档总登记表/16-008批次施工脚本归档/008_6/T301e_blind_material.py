# -*- coding: utf-8 -*-
"""008-6 · g6-b005 试点复核材料生成（b001 V02 38 条 + b002 V12 56 条）。
盲评口径：给 reviewer_b 的材料**不含机判六维/五态**，只给 claim_text + quote + 卷，避免锚定。
reviewer_a（主会话）另走独立判读，裁决时对照机判。
输出：script/008_6/g6b005_blind_material.md（子代理读这个）
      script/008_6/g6b005_full_material.tsv（含机判，主会话裁决用）
"""
import csv, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
OUT_BLIND = "script/008_6/g6b005_blind_material.md"
OUT_FULL = "script/008_6/g6b005_full_material.tsv"
BATCHES = ["b001", "b002"]

con = duckdb.connect(G6, read_only=True)
rows = []
for fn in BATCHES:
    with open(f"script/008_6/batches/{fn}.tsv", encoding="utf-8") as f:
        rd = csv.DictReader(f, delimiter="\t")
        for r in rd:
            rows.append(r)
print("材料条数:", len(rows))

# 盲评材料（不含机判）
with open(OUT_BLIND, "w", encoding="utf-8") as f:
    f.write("# 008-6 g6-b005 盲评材料（b001 V02 + b002 V12）\n\n")
    f.write("共 " + str(len(rows)) + " 条。请对每条独立判六维 T/E/A/F/P/L（1—5 整数）并按守序链给五态。\n")
    f.write("判据见随附说明（quality-rubric §四）。**不要参考任何机判结论**（本材料不含）。\n\n")
    for i, r in enumerate(rows, 1):
        f.write(f"## {i}. {r['claim_id']} | 卷 {r['vol']} | 章 {r['ch']}\n")
        f.write(f"claim: {r['claim_text']}\n")
        f.write(f"quote: {r['first_quote']}\n\n")
print("blind ->", OUT_BLIND)

# 全材料（含机判，主会话裁决用）
cols = ["seq", "claim_id", "vol", "ch", "verdict", "judge_e", "n_ent", "n_hit",
        "hit_rate", "claim_len", "quote_len", "claim_text", "first_quote"]
with open(OUT_FULL, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
print("full ->", OUT_FULL)
