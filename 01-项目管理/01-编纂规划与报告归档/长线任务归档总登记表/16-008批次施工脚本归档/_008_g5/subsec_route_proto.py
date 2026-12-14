"""【只读可行性原型】claim→卷内小节/S节 路由：在 claim 所属 V- 卷内，用小节/S节标题的
汉字 2-gram 与 ASCII 词在 claim_text 中的命中率打分，取最高。测覆盖率/质量，不写库。
输出 script/_008_g5/subsec_route_proto.tsv 与分布统计。"""
import csv
import re
import duckdb
from collections import defaultdict

TARGETS = "05-卷册大纲/映射/targets.tsv"
G5 = "04-现代研究文献/historical_claims_audit_g5.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"


def norm(s):
    return re.sub(r"\s+", "", str(s or ""))


def grams(title):
    t = norm(title)
    t = re.sub(r"[，。：；、（）()《》""''·“”‘’—-]", "", t)
    if len(t) < 2:
        return set()
    return {t[i:i + 2] for i in range(len(t) - 1)}


# vol_no -> [(node_id, level, title_grams)]
vol_nodes = defaultdict(list)
with open(TARGETS, encoding="utf-8") as fh:
    rd = csv.reader(fh, delimiter="\t")
    next(rd)
    for f in rd:
        if len(f) < 7:
            continue
        node, level, vol, title = f[0], f[1], f[3], f[6]
        if level in ("sec", "subsec") and vol and title:
            vol_nodes[str(vol)].append((node, level, grams(title), title))

# claims in g5 + their V- vol
g = duckdb.connect(G5, read_only=True)
rows = g.execute("SELECT claim_id, target_uid FROM slot_assignment_g5 WHERE target_uid LIKE 'V-%'").fetchall()
g.close()
claim_vol = {}
for cid, tuid in rows:
    m = re.match(r"V-(\d+)", tuid)
    if m:
        claim_vol[cid] = str(int(m.group(1)))

cdb = duckdb.connect(CLAIM_DB, read_only=True)
ids = list(claim_vol)
ctext = {}
for i in range(0, len(ids), 500):
    chunk = ids[i:i + 500]
    q = ",".join("'" + c.replace("'", "''") + "'" for c in chunk)
    for cid, txt in cdb.execute(f"SELECT claim_id, coalesce(claim_text,'') FROM claim WHERE claim_id IN ({q})").fetchall():
        ctext[cid] = norm(txt)
cdb.close()

out = []
from collections import Counter
dist = Counter()
for cid in ids:
    vol = claim_vol[cid]
    ct = ctext.get(cid, "")
    nodes = vol_nodes.get(vol, [])
    best = (0.0, None, None)
    if ct and nodes:
        for node, level, gset, title in nodes:
            if not gset:
                continue
            hit = sum(1 for x in gset if x in ct)
            sc = hit / len(gset)
            if sc > best[0]:
                best = (sc, node, level)
    sc, node, level = best
    band = "NONE" if not node else ("HIGH" if sc >= 0.6 else "MID" if sc >= 0.35 else "LOW")
    dist[band] += 1
    out.append((cid, vol, node or "", level or "", round(sc, 3), band))

print("claims(V-卷级):", len(ids))
print("路由分布:", dict(dist))
with open("script/_008_g5/subsec_route_proto.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("claim_id\tvol\tbest_node\tlevel\tbest_score\tband\n")
    for r in out:
        fh.write("\t".join(str(x) for x in r) + "\n")
print("样例 HIGH:")
for r in out:
    if r[5] == "HIGH":
        print("  ", r)
        if r[0] and len([1]) : pass