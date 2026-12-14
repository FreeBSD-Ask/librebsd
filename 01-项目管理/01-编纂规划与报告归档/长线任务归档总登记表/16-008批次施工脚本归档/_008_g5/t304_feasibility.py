"""T304 可行性实测（只读）：疑库章 slug 对当前树章标题唯一匹配的规模，及其新卷分布。
仅统计，不写库、不判四态。"""
import collections
import csv
import re

TARGETS = "05-卷册大纲/映射/targets.tsv"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
import duckdb

title_vols = collections.defaultdict(set)
with open(TARGETS, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["level"] == "ch":
            title_vols[r["title"].strip()].add(r["vol_no"])

con = duckdb.connect(DOUBT_DB, read_only=True)
rows = con.execute("SELECT id, outline_path FROM doubts_to_resolve WHERE outline_path IS NOT NULL").fetchall()
con.close()

pat = re.compile(r"第([0-9]+)卷-([^/]+)/第[0-9]+章-([^/]+)/")
uniq = {}   # doubt_id -> (new_vol, ch_title)
amb = 0
nomatch = 0
noparse = 0
per_vol = collections.Counter()
for did, p in rows:
    m = pat.search(p or "")
    if not m:
        noparse += 1
        continue
    chs = m.group(3).strip()
    vols = title_vols.get(chs)
    if not vols:
        nomatch += 1
    elif len(vols) == 1:
        v = next(iter(vols))
        uniq[did] = (v, chs)
        per_vol[v] += 1
    else:
        amb += 1

print("doubts总(有路径):", len(rows))
print("不可解析(非第N卷/第M章):", noparse)
print("章slug零命中:", nomatch)
print("章slug多处歧义:", amb)
print("唯一匹配:", len(uniq))
print("唯一匹配按新卷(前30):", dict(sorted(per_vol.items(), key=lambda kv: -kv[1])[:30]))
mine = {"1", "4", "13", "25", "35", "50", "65", "68"}
print("落本组八卷(唯一匹配):", sum(v for k, v in per_vol.items() if k in mine), {k: per_vol[k] for k in per_vol if k in mine})