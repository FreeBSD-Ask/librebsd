# -*- coding: utf-8 -*-
"""008-7 · T304 探查：旧 24 卷疑库中，旧章名无法精确匹配新章的疑库，
经归一化（去标点／全半角／空白）后能否映射到 dg7 七卷。只读，不写盘。
"""
import re
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[2]
MAPPING = ROOT / "05-卷册大纲" / "映射" / "mapping.duckdb"
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
DOUBTS = ROOT / "04-现代研究文献" / "06-存疑数据库" / "doubts_standalone.duckdb"
DG7 = (3, 7, 23, 38, 41, 60, 62)


def norm(s: str) -> str:
    if not s:
        return ""
    s = s.strip()
    # 全角→半角
    s = s.translate({0xFF01: 0x21, 0xFF08: 0x28, 0xFF09: 0x29, 0xFF0C: 0x2C,
                     0xFF0E: 0x2E, 0xFF1A: 0x3A, 0xFF1B: 0x3B, 0x2014: 0x2D,
                     0x2018: 0x27, 0x2019: 0x27, 0x201C: 0x22, 0x201D: 0x22,
                     0x3000: 0x20})
    # 去所有标点/空白
    s = re.sub(r"[\s\-_/／·,.:;:'\"()（）\[\]{}<>，。：；、！？「」『』《》〈〉【】]+", "", s)
    return s.lower()


con = duckdb.connect(str(MAPPING), read_only=True)
con.execute(f"ATTACH '{AUDIT.as_posix()}' AS au (READ_ONLY)")
con.execute(f"ATTACH '{DOUBTS.as_posix()}' AS db (READ_ONLY)")

# 新卷→章名 归一映射
newchap = con.execute(
    """
    SELECT CAST(split_part(ts.path,'/',2) AS INT) AS newvol,
           regexp_replace(split_part(ts.path,'/',3), '^第[0-9]+章-', '') AS chapname,
           ts.path
    FROM au.target_set ts
    WHERE ts.path LIKE '05-卷册大纲/第%卷-%/第%章-%'
    """
).fetchall()
nc_index = {}  # (newvol, norm_chapname) -> path
for nv, cn, p in newchap:
    nc_index.setdefault((nv, norm(cn)), p)

# 旧疑库 conforming 路径
rows = con.execute(
    """
    SELECT id, outline_path,
           split_part(outline_path,'/',2) AS volname,
           regexp_replace(split_part(outline_path,'/',3), '^第[0-9]+章-', '') AS chapname
    FROM db.doubts_to_resolve
    WHERE outline_path LIKE '05-卷册大纲/第%卷-%/第%章-%'
    """
).fetchall()
con.close()

total = len(rows)
unmapped = []
for did, path, volname, chapname in rows:
    # 精确匹配
    nv = None
    for (v, cn), p in nc_index.items():
        if cn == norm(chapname):
            nv = v
            break
    if nv is None:
        unmapped.append((did, path, volname, chapname))

print(f"conforming 疑库 {total}；精确未匹配 {len(unmapped)}")

# 对未匹配者做归一匹配
recovered = []
still = []
for did, path, volname, chapname in unmapped:
    n = norm(chapname)
    hit = None
    for (v, cn), p in nc_index.items():
        if cn == n:
            hit = v
            break
    if hit is not None:
        recovered.append((did, path, volname, chapname, hit))
    else:
        still.append((did, path, volname, chapname))

print(f"归一后恢复 {len(recovered)}；仍无匹配 {len(still)}")
dg7_rec = [r for r in recovered if r[4] in DG7]
print(f"归一恢复中属 dg7 卷 {len(dg7_rec)}：", sorted({r[4] for r in dg7_rec}))
from collections import Counter
print("dg7 恢复分卷:", dict(Counter(r[4] for r in dg7_rec)))
print("仍无匹配样例(10):")
for r in still[:10]:
    print("  ", r[2], "|", r[3])
