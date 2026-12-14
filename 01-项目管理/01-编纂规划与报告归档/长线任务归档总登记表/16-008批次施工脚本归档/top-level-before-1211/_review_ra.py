# -*- coding: utf-8 -*-
"""007 已完成部分全量复核｜registry + 归档（只读）。临时脚本，不入库。"""
import os, csv, hashlib, collections

ROOT = r"D:\librebsd"
REG = os.path.join(ROOT, "00-编纂规则与格式规范/01-规则/脚本与命令/db_registry.tsv")
FOL = os.path.join(ROOT, "11-元数据接口/09-文件夹数据库索引/folder_db_registry.csv")
ARC = os.path.join(ROOT, "03-原始史料库/11-邮件列表史料/archived_shards.tsv")

def exists_rel(p):
    return os.path.exists(os.path.join(ROOT, p.replace("/", os.sep)))

# --- db_registry ---
with open(REG, encoding="utf-8") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
hit = miss = 0
miss_list = []
sv = collections.Counter()
for r in rows:
    p = r.get("path", "")
    sv[r.get("storage_version", "")] += 1
    if exists_rel(p):
        hit += 1
    else:
        miss += 1
        miss_list.append(r.get("db_name", "") + " :: " + p)
print("== db_registry ==")
print("库数:", len(rows), "路径命中:", hit, "缺失:", miss)
print("storage_version 分布:", dict(sv))
if miss_list:
    print("缺失清单(前20):")
    for m in miss_list[:20]:
        print("  -", m)

# --- folder_db_registry ---
with open(FOL, encoding="utf-8") as f:
    fol_rows = list(csv.DictReader(f))
print("\n== folder_db_registry ==")
print("行数:", len(fol_rows), "列:", list(fol_rows[0].keys()) if fol_rows else [])

# --- archived_shards ---
with open(ARC, encoding="utf-8") as f:
    arc = list(csv.DictReader(f, delimiter="\t"))
fam = collections.Counter(r.get("family", "") for r in arc)
keep = collections.Counter(r.get("keep_until", "") for r in arc)
src_exists = sum(1 for r in arc if exists_rel(r.get("path", "")))
sha_ok = sum(1 for r in arc if r.get("sha256", "").strip())
print("\n== archived_shards ==")
print("分片数:", len(arc), "family:", dict(fam))
print("keep_until:", dict(keep))
print("源文件存在:", src_exists, "/", len(arc), "  sha256 非空:", sha_ok)

# 抽样 6 行复算 sha256（3 freebsd + 3 netbsd）
def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fp:
        for b in iter(lambda: fp.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

picked = [r for r in arc if r["family"] == "freebsd"][:3] + [r for r in arc if r["family"] == "netbsd"][:3]
print("\nsha256 抽样复算:")
for r in picked:
    p = os.path.join(ROOT, r["path"].replace("/", os.sep))
    if not os.path.exists(p):
        print("  ", r["db_file"], "源缺失")
        continue
    actual = sha256(p)
    ok = (actual == r["sha256"].strip())
    print("  ", r["family"], r["db_file"], "MATCH" if ok else ("MISMATCH " + actual[:16]))