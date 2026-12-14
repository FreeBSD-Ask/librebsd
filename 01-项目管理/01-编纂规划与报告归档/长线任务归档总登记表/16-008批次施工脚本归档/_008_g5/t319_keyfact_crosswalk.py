"""T319 试点（只读，不写库）：本组 324 疑点的 doubt_keywords ↔ references_fulltext.key_facts
（fact_text＋source_quote）交叉复核，逐疑点留痕命中/未命中。产出 t319_keyfact_crosswalk.tsv。"""
import csv
import json
import re

import duckdb

G5 = "04-现代研究文献/historical_claims_audit_g5.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
OUT = "script/_008_g5/t319_keyfact_crosswalk.tsv"

# 我的 324 疑点
my_ids = [r[0] for r in duckdb.connect(G5, read_only=True).execute(
    "SELECT doubt_id FROM doubt_review_008_g5").fetchall()]

d = duckdb.connect(DOUBT_DB, read_only=True)
idsql = ",".join("'" + x.replace("'", "''") + "'" for x in my_ids)
drows = d.execute(f"SELECT id, doubt_keywords FROM doubts_to_resolve WHERE id IN ({idsql})").fetchall()
d.close()

# key_facts 全文（fact_text＋source_quote + reference_id）
rf = duckdb.connect(REF_DB, read_only=True)
kf = rf.execute("SELECT reference_id, coalesce(fact_text,''), coalesce(source_quote,'') FROM key_facts").fetchall()
rf.close()
# 预拼 haystack（小写）
kf_hay = [(rid, (ft + " " + sq).lower(), ft[:60]) for rid, ft, sq in kf]
print("key_facts 载入:", len(kf_hay))

def kws(s):
    if not s:
        return []
    try:
        a = json.loads(s)
        return [str(x).strip() for x in a if str(x).strip()]
    except Exception:
        return re.findall(r"[A-Za-z0-9\-\.]+|[\u4e00-\u9fff]{2,}", s)

# 预计算倒排索引：关键词 → 命中 key_facts 的 reference 集合（含 fact_text/source_quote）
allkw = set()
parsed = []
for did, kws_raw in drows:
    ks = [k.lower() for k in kws(kws_raw) if len(k) >= 2]
    parsed.append((did, ks))
    allkw.update(ks)
print("distinct 疑点关键词:", len(allkw))
inv = {k: set() for k in allkw}
first_fact = {}
for rid, hay, fthead in kf_hay:
    for k in allkw:
        if k in hay:
            inv[k].add(rid)
            first_fact.setdefault(k, fthead)
df = {k: len(v) for k, v in inv.items()}

DFMAX = 20
hits = 0
gen_hits = 0
rows = []
for did, ks in parsed:
    dist_ks = [k for k in ks if df[k] <= DFMAX]
    matched = set()
    for k in dist_ks:
        matched |= inv[k]
    sample = ""
    for k in dist_ks:
        if inv[k]:
            sample = first_fact.get(k, "")
            break
    generic_matched = any(inv[k] for k in ks)
    if matched:
        hits += 1
    elif generic_matched:
        gen_hits += 1
    rows.append((did, str(len(ks)), str(len(matched)), sample))

with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("doubt_id\tkw_count\tmatched_ref_count\tsample_fact\n")
    for r in rows:
        fh.write("\t".join(r).replace("\t", " ") if False else "\t".join(r) + "\n")

print("疑点:", len(rows), "区分性命中:", hits, "仅通用词命中(噪声):", gen_hits,
      "全无命中:", len(rows) - hits - gen_hits,
      "(区分性命中率 %.1f%%)" % (100 * hits / max(1, len(rows))))