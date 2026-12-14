# -*- coding: utf-8 -*-
"""008-6 · g6-b003 机判可疑行筛查（不改共享 judge 引擎，U-06 合规）。
启发式：claim 的拉丁实体（专名/版本/数字词）在 evidence quote 的命中率。
机判 E 维只看 strength/等级、不核 claim↔quote；本筛查标出"claim 实体多但 quote 命中少"的可疑行，
供人工优先复核（服务 U-07，缩小复核范围）。落 _g6.suspect_b003。
"""
import re, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "008-6-b003-suspect-20261207"

ENT = re.compile(r"[A-Za-z][A-Za-z0-9.+\-]{1,}")
STOP = set("the of and to in a an is are was were for on by with as at be this that it from or not which which its we you they his her their our can will has have had do does did but so if then than such all any no more most other some only own same very just also into over after before under about between through during".split())

g6 = duckdb.connect(G6)
hc = duckdb.connect(HC, read_only=True)

rows = g6.execute("select claim_id,verdict,e from slot_assignment_g6").fetchall()
print("待筛查:", len(rows))

def ents(text):
    s, out = set(), set()
    for m in ENT.finditer(text or ""):
        w = m.group(0).lower()
        if len(w) < 2 or w in STOP: continue
        # 核心（去版本后缀）也入，便于 quote 命中
        core = w.split(".")[0]
        s.add(w)
        if len(core) >= 3: s.add(core)
    return s

# 批量取 claim + 首条 quote
claim_ids = [r[0] for r in rows]
quotes = {}
for i in range(0, len(claim_ids), 5000):
    chunk = claim_ids[i:i+5000]
    q = "select claim_id, claim_text from claim where claim_id in (" + ",".join(["?"]*len(chunk)) + ")"
    for cid, t in hc.execute(q, chunk).fetchall():
        quotes[cid] = [t or ""]
# quote
for i in range(0, len(claim_ids), 5000):
    chunk = claim_ids[i:i+5000]
    q = ("select ce.claim_id, substr(e.quote,1,600) from claim_evidence ce "
         "join evidence e on ce.evidence_id=e.evidence_id where ce.claim_id in (" + ",".join(["?"]*len(chunk)) + ")")
    for cid, qt in hc.execute(q, chunk).fetchall():
        quotes.setdefault(cid, [""]).append(qt or "")

g6.execute("DROP TABLE IF EXISTS suspect_b003")
g6.execute("""CREATE TABLE suspect_b003 (
  claim_id VARCHAR NOT NULL, verdict VARCHAR, judge_e INT,
  n_ent INT, n_hit INT, hit_rate DOUBLE, claim_len INT, quote_len INT, suspect BOOLEAN NOT NULL, batch VARCHAR NOT NULL)""")
g6.execute("DELETE FROM suspect_b003 WHERE batch=?", [BATCH])

n_suspect = 0
buf = []
for cid, verdict, e in rows:
    ct = quotes.get(cid, [""])[0]
    ce = ents(ct)
    qt = " ".join(quotes.get(cid, [""])[1:]).lower()
    cl, ql = len(ct), len(qt)
    hit = sum(1 for w in ce if w in qt) if ce else 0
    rate = (hit/len(ce)) if ce else 1.0
    # 失配信号：实体命中率低 OR（claim 长断言 quote 短，实体命中率<0.6）
    suspect = e >= 3 and (
        (len(ce) >= 3 and rate < 0.5) or
        (cl > 90 and ql * 2.5 < cl and rate < 0.6)
    )
    if suspect: n_suspect += 1
    buf.append([cid, verdict, e, len(ce), hit, round(rate,3), cl, ql, suspect, BATCH])

for r in buf:
    g6.execute("INSERT INTO suspect_b003 VALUES (?,?,?,?,?,?,?,?,?,?)", r)

print(f"可疑行: {n_suspect} / {len(rows)} = {100*n_suspect/len(rows):.1f}%")
print("按机判五态可疑分布:", dict(g6.execute(
  "select verdict,count(*) from suspect_b003 where batch=? and suspect group by 1 order by 2 desc",[BATCH]).fetchall()))