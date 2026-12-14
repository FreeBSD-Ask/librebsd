"""T304 疑库→新卷 归并映射（只读，本组八卷切片）：
四代路径：
 (A) 旧24卷章级 第NN卷-old/第M章-slug/...   → 旧树(mapping.tsv)→S节→targets.vol_no
 (B) 旧24卷级   第NN卷-old/卷末书目述评.md 等 → 旧卷目录→卷下全部 S 落点→vols
 (C) 新76卷     第NN卷-<新题>/...           → 卷题对 targets.vol 标题→vol_no
 (D) shenyue/jianyi_by_volume2/NN-<新题>.md → NN 前缀即新卷号
输出：script/_008_g5/doubt2vol_g5.tsv（doubt_id, path_gen, new_vols, method）
统计本组八卷；不写任何库。"""
import collections
import csv
import os
import re

OLD_ROOT = "旧大纲-20261023"
MAPPING = "05-卷册大纲/映射/mapping.tsv"
TARGETS = "05-卷册大纲/映射/targets.tsv"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
OUT = "script/_008_g5/doubt2vol_g5.tsv"
MY_VOLS = {"1", "4", "13", "25", "35", "50", "65", "68"}
import duckdb

# 索引
old_idx = {}
old_vol_dirs = set()
for vol in os.listdir(OLD_ROOT):
    vpath = os.path.join(OLD_ROOT, vol)
    if not os.path.isdir(vpath):
        continue
    old_vol_dirs.add(vol)
    for ch in os.listdir(vpath):
        if os.path.isdir(os.path.join(vpath, ch)):
            m = re.match(r"第[0-9]+章-(.+)", ch)
            if m:
                old_idx[(vol, m.group(1))] = f"{OLD_ROOT}/{vol}/{ch}"

s2vol = {}
v2title = {}
vnum2title = {}
with open(TARGETS, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["node_id"].startswith("S-"):
            s2vol[r["node_id"]] = r["vol_no"]
        if r["level"] == "vol":
            v2title[r["vol_no"]] = r["title"].strip()
            vnum2title[r["vol_no"]] = r["title"].strip()

chap_targets = collections.defaultdict(list)
vol_targets = collections.defaultdict(list)
with open(MAPPING, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        sr = r["source_relpath"]
        tid = r["target_id"].strip()
        if not tid.startswith("S-"):
            continue
        parts = sr.split("/")
        if len(parts) >= 4:                       # 旧大纲/卷/章/.../leaf
            chap = "/".join(parts[:3])
            chap_targets[chap].append(tid)
        if len(parts) >= 3:
            volp = "/".join(parts[:2])
            vol_targets[volp].append(tid)

# 新树卷题 → vol_no（去空白），供 (C) 匹配
title2vol = {re.sub(r"\s+", "", t): v for v, t in v2title.items()}

pat_ch = re.compile(r"(第[0-9]+卷-[^/]+)/(第[0-9]+章-[^/]+)/")
pat_vol = re.compile(r"05-卷册大纲/(第[0-9]+卷-[^/]+)/")
pat_new76 = re.compile(r"^(第[0-9]+卷-[^/]+)/")
pat_shen = re.compile(r"shenyue/jianyi_by_volume2/([0-9]+)-(.+)\.md")

con = duckdb.connect(DOUBT_DB, read_only=True)
rows = con.execute("SELECT id, outline_path FROM doubts_to_resolve WHERE outline_path IS NOT NULL").fetchall()
con.close()


def oldvol_of(vol_dir, cs):
    """(B)/(A) 用：旧卷目录下全部 S 落点→vols"""
    tids = vol_targets.get(f"{OLD_ROOT}/{vol_dir}", [])
    return {s2vol[t] for t in tids if t in s2vol}


out = []
gen = collections.Counter()
for did, p in rows:
    p = p or ""
    vols = set()
    g = ""
    m = pat_ch.search(p)
    if m:
        vol_dir, ch_seg = m.group(1).strip(), m.group(2).strip()
        cm = re.match(r"第[0-9]+章-(.+)", ch_seg)
        cs = cm.group(1) if cm else ch_seg
        oldchap = old_idx.get((vol_dir, cs))
        if oldchap:
            tids = chap_targets.get(oldchap, [])
            vols = {s2vol[t] for t in tids if t in s2vol}
            g = "A_old24_chap"
        elif vol_dir in old_vol_dirs:
            vols = oldvol_of(vol_dir, cs)
            g = "B_old24_vol"
    if not g:
        m = pat_vol.search(p)
        if m and m.group(1) in old_vol_dirs:
            vols = oldvol_of(m.group(1), "")
            g = "B_old24_vol"
        elif m and m.group(1) and m.group(1).split("-", 1)[1] in title2vol.values():
            pass
    if not g:
        m = pat_new76.search(p)
        if m:
            title = m.group(1).split("-", 1)[1]
            key = re.sub(r"\s+", "", title)
            if key in title2vol:
                vols = {title2vol[key]}
                g = "C_new76"
    # C2：任意位置的 第NN卷-<title>，标题须等于该 NN 新卷题（防旧24卷名误当新卷）
    if not g:
        for mm in re.finditer(r"第([0-9]+)卷-([^/]+)", p):
            nn, title = mm.group(1), mm.group(2)
            if nn in v2title and re.sub(r"\s+", "", title) == re.sub(r"\s+", "", v2title[nn]):
                vols = {nn}
                g = "C2_new76_title"
                break
    if not g:
        m = pat_shen.search(p)
        if m:
            nn = str(int(m.group(1)))
            if nn in vnum2title:
                vols = {nn}
                g = "D_shenyue"
    # F1：裸 第NN卷/ 无卷题（如 05-卷册大纲/第50卷/第4章/V50.4.1.1）→ 新卷按 NN
    if not g:
        mb = re.search(r"(?:^|/)第([0-9]+)卷/", p)
        if mb:
            nn = str(int(mb.group(1)))
            if nn in vnum2title:
                vols = {nn}
                g = "F1_bare_new_vol"
    # F2：裸 第NN卷-<oldtitle>/（无 05- 前缀、无章，如 第05卷-freebsd的工程化奠基/00-总览.md）→ 旧卷
    if not g:
        mb = re.match(r"第([0-9]+)卷-([^/]+)/", p)
        if mb and mb.group(0).split("/")[0] in old_vol_dirs:
            vols = oldvol_of(mb.group(0).split("/")[0], "")
            g = "F2_bare_old_vol"
    if not g:
        g = "E_unmapped"
    gen[g] += 1
    out.append((did, g, ",".join(sorted(vols, key=lambda x: int(x))) if vols else ""))

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("doubt_id\tpath_gen\tnew_vols\n")
    for row in out:
        fh.write("\t".join(row) + "\n")

print("总:", len(out), "代分布:", dict(gen))
# 本组八卷
per_vol = collections.Counter()
single = 0
for did, g, vs in out:
    vsl = set(vs.split(",")) if vs else set()
    inter = vsl & MY_VOLS
    if inter:
        for v in inter:
            per_vol[v] += 1
        if len(vsl) == 1:
            single += 1
print("本组八卷交集非零 doubt:", sum(1 for _, _, vs in out if vs and set(vs.split(',')) & MY_VOLS))
print("单一卷且属本组:", single)
print("本组各卷(交集计):", dict(sorted(per_vol.items(), key=lambda kv: int(kv[0]))))
print("写:", OUT)