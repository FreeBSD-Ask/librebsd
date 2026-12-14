"""T304 旧→新映射链可行性实测（只读）：
疑库 outline_path（更早结构，第N章）。
链：doubt(卷名, 章标题slug) → 旧大纲-20261023/卷/第NNN章-<same slug> → mapping.tsv(source_relpath→target_id) → 新卷。
统计各环节命中率，落本组八卷可映射的 doubt 数。不写库。"""
import collections
import csv
import os
import re

OLD_ROOT = "旧大纲-20261023"
MAPPING = "05-卷册大纲/映射/mapping.tsv"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
import duckdb

# 1) 旧树索引：(卷目录名, 章标题slug) → 旧卷目录名/章目录名
old_idx = {}
old_vol_names = set()
for vol in os.listdir(OLD_ROOT):
    vpath = os.path.join(OLD_ROOT, vol)
    if not os.path.isdir(vpath):
        continue
    old_vol_names.add(vol)
    for ch in os.listdir(vpath):
        cpath = os.path.join(vpath, ch)
        if not os.path.isdir(cpath):
            continue
        m = re.match(r"第[0-9]+章-(.+)", ch)
        if m:
            old_idx[(vol, m.group(1))] = (vol, ch)
print("旧树卷数:", len(old_vol_names), "章签名数:", len(old_idx))

# 2) 疑库路径解析：第NN卷-<volname>/第M章-<chslug>/...
#    抓完整卷目录名（含 第NN卷- 前缀）与完整章目录名
pat = re.compile(r"(第[0-9]+卷-[^/]+)/(第[0-9]+章-[^/]+)/")

# volname 在疑库与旧树间可能有别（疑库卷名 vs 旧树卷名）；先看疑库卷名是否 ⊆ 旧树卷名
con = duckdb.connect(DOUBT_DB, read_only=True)
rows = con.execute("SELECT id, outline_path FROM doubts_to_resolve WHERE outline_path IS NOT NULL").fetchall()
con.close()
print("疑库有路径:", len(rows))

# 疑库卷名 collect
doubt_vols = collections.Counter()
parsed = []
for did, p in rows:
    m = pat.search(p or "")
    if not m:
        continue
    vol_dir = m.group(1).strip()          # 完整卷目录名，如 第01卷-unix的起源
    ch_seg = m.group(2).strip()           # 完整章目录名，如 第1章-multics的起源与三方合作
    cm = re.match(r"第[0-9]+章-(.+)", ch_seg)
    cs = cm.group(1) if cm else ch_seg    # 章标题 slug
    doubt_vols[vol_dir] += 1
    parsed.append((did, vol_dir, cs))
print("疑库可解析:", len(parsed), "不可解析:", len(rows) - len(parsed))
print("疑库卷名数:", len(doubt_vols))
print("疑库卷名 vs 旧树卷名 完全一致者:", sum(1 for v in doubt_vols if v in old_vol_names), "/", len(doubt_vols))

# 3) 按 (卷目录名, 章slug) 对旧树
hit = 0
miss_vol = 0
miss_ch = 0
matched = []  # (doubt_id, old_vol, old_ch)
for did, vn, cs in parsed:
    if vn not in old_vol_names:
        miss_vol += 1
        continue
    key = (vn, cs)
    if key in old_idx:
        hit += 1
        ov, oc = old_idx[key]
        matched.append((did, ov, oc))
    else:
        miss_ch += 1
print("卷名命中且章slug命中:", hit)
print("卷名不匹配:", miss_vol)
print("卷名命中但章slug不命中:", miss_ch)

# 4) 抽样看章slug不命中的形态
shown = 0
for did, vn, cs in parsed:
    if vn in old_vol_names and (vn, cs) not in old_idx and shown < 8:
        print("  miss:", vn, "|", cs)
        shown += 1