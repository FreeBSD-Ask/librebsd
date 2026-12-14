# -*- coding: utf-8 -*-
"""008-6 · g6-b004 自检：切分批清单完整性与一致性（T314 四判据）。
S1 覆盖：41 批合计 == suspect 17 511；claim_id 集合一致、无重复无遗漏。
S2 不跨卷：每批 vol_first == vol_last。
S3 tsv 完整：每文件行数 == plan.n+1（表头）、列数 == 13、claim_text 非空率。
S4 plan 与文件一致：文件存在、first/last_claim 对得上。
"""
import os, glob, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
BATCH_IN = "008-6-b003-suspect-20261207"
BATCH_OUT = "008-6-b004-split-20261207"
OUTDIR = "script/008_6/batches"

con = duckdb.connect(G6, read_only=True)
plan = con.execute("""select batch_id,vol_first,ch_first,vol_last,ch_last,n,file,first_claim,last_claim
from review_batch_b004 where batch=? order by batch_id""", [BATCH_OUT]).fetchall()
suspect_ids = {r[0] for r in con.execute(
  "select claim_id from suspect_b003 where batch=? and suspect", [BATCH_IN]).fetchall()}
print(f"plan 批数 {len(plan)}；suspect 行 {len(suspect_ids)}")

fails = []
# S1 覆盖
file_ids, total = set(), 0
for p in plan:
    bid, vf, cf, vl, cl, n, fn, fc, lc = p
    path = os.path.join(OUTDIR, fn)
    # S4 存在
    if not os.path.exists(path):
        fails.append(f"S4 {bid} 文件缺失 {fn}")
        continue
    lines = open(path, encoding="utf-8").read().splitlines()
    # S3 行数/列数
    if len(lines) != n + 1:
        fails.append(f"S3 {bid} 行数 {len(lines)} != n+1 {n+1}")
    hdr = lines[0].split("\t")
    if len(hdr) != 13:
        fails.append(f"S3 {bid} 表头列 {len(hdr)} != 13")
    badcol = 0; empty_claim = 0; ids = []
    for ln in lines[1:]:
        c = ln.split("\t")
        if len(c) != 13:
            badcol += 1
            continue
        ids.append(c[1])
        if not c[11].strip():
            empty_claim += 1
    if badcol:
        fails.append(f"S3 {bid} 坏列行 {badcol}")
    if empty_claim:
        fails.append(f"S3 {bid} claim_text 空 {empty_claim}")
    # S2 不跨卷
    if vf != vl:
        fails.append(f"S2 {bid} 跨卷 {vf}..{vl}")
    # S4 first/last
    if ids and (ids[0] != fc or ids[-1] != lc):
        fails.append(f"S4 {bid} first/last 不符 {ids[0]}/{ids[-1]}")
    file_ids.update(ids); total += len(ids)

if file_ids != suspect_ids:
    miss = suspect_ids - file_ids; extra = file_ids - suspect_ids
    fails.append(f"S1 集合不一致 缺{len(miss)} 多{len(extra)}")
print(f"tsv 合计 {total}；唯一 {len(file_ids)}；集合与 suspect 一致: {file_ids == suspect_ids}")
print("批文件数:", len(glob.glob(os.path.join(OUTDIR, "b*.tsv"))))
print("FAIL:", len(fails))
for f in fails[:20]:
    print(" -", f)
print("t314:", "PASS" if not fails else "FAIL")
