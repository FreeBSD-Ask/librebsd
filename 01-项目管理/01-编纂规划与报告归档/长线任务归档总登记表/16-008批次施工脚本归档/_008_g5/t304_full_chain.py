"""T304 完整旧→新映射链（只读，不写库）：
doubt(卷目录, 章标题slug) → 旧大纲-20261023/章目录 → mapping.tsv(source_relpath 前缀) target_id=S-xxx
→ targets.tsv(S-xxx→vol_no) → 新卷。
统计每条 doubt 落到的 新卷集合；算本组八卷(V01/V04/V13/V25/V35/V50/V65/V68)可归属 doubt 数。
另探不可解析 1065 条与 6 个不匹配卷名的形态。"""
import collections
import csv
import os
import re

OLD_ROOT = "旧大纲-20261023"
MAPPING = "05-卷册大纲/映射/mapping.tsv"
TARGETS = "05-卷册大纲/映射/targets.tsv"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
MY_VOLS = {"1", "4", "13", "25", "35", "50", "65", "68"}
import duckdb

# 1) 旧树索引：(卷目录名, 章标题slug) -> 章目录相对路径
old_idx = {}
for vol in os.listdir(OLD_ROOT):
    vpath = os.path.join(OLD_ROOT, vol)
    if not os.path.isdir(vpath):
        continue
    for ch in os.listdir(vpath):
        cpath = os.path.join(vpath, ch)
        if not os.path.isdir(cpath):
            continue
        m = re.match(r"第[0-9]+章-(.+)", ch)
        if m:
            old_idx[(vol, m.group(1))] = f"{OLD_ROOT}/{vol}/{ch}"

# 2) targets.tsv: S-xxx -> vol_no
s2vol = {}
with open(TARGETS, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["node_id"].startswith("S-"):
            s2vol[r["node_id"]] = r["vol_no"]

# 3) mapping.tsv: 旧章目录前缀 -> 目标 S 列表（按 source_relpath 归并到章目录）
#    先建 前缀->targets；用章目录路径做前缀
chap_targets = collections.defaultdict(list)
with open(MAPPING, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        sr = r["source_relpath"]
        tid = r["target_id"].strip()
        if not tid or not tid.startswith("S-"):
            continue
        # 取 source_relpath 的 卷/章 目录前缀
        parts = sr.split("/")
        if len(parts) >= 3:
            chap = "/".join(parts[:3])  # 旧大纲-.../第NN卷-.../第NNN章-...
            chap_targets[chap].append(tid)

# 4) doubt 解析 → 旧章目录 → 新卷集合
pat = re.compile(r"(第[0-9]+卷-[^/]+)/(第[0-9]+章-[^/]+)/")
con = duckdb.connect(DOUBT_DB, read_only=True)
rows = con.execute("SELECT id, outline_path FROM doubts_to_resolve WHERE outline_path IS NOT NULL").fetchall()
con.close()

noparse = []
volmiss = []
chmiss = []
mapped = []          # (doubt_id, set(vols))
nomap = []           # 旧章对上了但章内无 S 落点
for did, p in rows:
    m = pat.search(p or "")
    if not m:
        noparse.append((did, p))
        continue
    vol_dir, ch_seg = m.group(1).strip(), m.group(2).strip()
    cm = re.match(r"第[0-9]+章-(.+)", ch_seg)
    cs = cm.group(1) if cm else ch_seg
    oldchap = old_idx.get((vol_dir, cs))
    if oldchap is None:
        if vol_dir not in {v for (v, _) in old_idx}:
            volmiss.append((did, vol_dir, cs))
        else:
            chmiss.append((did, vol_dir, cs))
        continue
    tids = chap_targets.get(oldchap, [])
    vols = {s2vol[t] for t in tids if t in s2vol}
    if not vols:
        nomap.append((did, oldchap))
    else:
        mapped.append((did, vols, oldchap))

print("总 doubt(有路径):", len(rows))
print("不可解析:", len(noparse), "卷名不匹配:", len(volmiss), "章slug不命中:", len(chmiss))
print("旧章对上且有 S 落点:", len(mapped), "旧章对上但章内无 S 落点:", len(nomap))

# 本组八卷归属：doubt 的新卷集合 与 MY_VOLS 有交集
mine = [d for (d, vols, oc) in mapped if vols & MY_VOLS]
print("落本组八卷(与 MY_VOLS 交集非空):", len(mine))
# 纯单一卷、且就是本组某卷
pure_mine = [(d, vols) for (d, vols, oc) in mapped if len(vols) == 1 and next(iter(vols)) in MY_VOLS]
print("单一新卷且属本组:", len(pure_mine))
# 分卷计数（doubt 可能跨多卷，按交集计）
per_vol = collections.Counter()
for (d, vols, oc) in mapped:
    for v in vols & MY_VOLS:
        per_vol[v] += 1
print("本组各卷 doubt 数(交集计):", dict(sorted(per_vol.items(), key=lambda kv: int(kv[0]))))

# 不可解析样本
print("--- 不可解析样本 ---")
for did, p in noparse[:6]:
    print("  ", p)
# 卷名不匹配样本
print("--- 卷名不匹配样本 ---")
for did, vn, cs in volmiss[:6]:
    print("  ", vn, "|", cs)