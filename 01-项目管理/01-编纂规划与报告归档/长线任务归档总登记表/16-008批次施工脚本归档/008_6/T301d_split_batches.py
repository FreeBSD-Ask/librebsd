# -*- coding: utf-8 -*-
"""008-6 · g6-b004 可疑清单切分为分批派单件（U-06 合规，纯清单结构化，不执行人工复核）。
输入：_g6.suspect_b003（17 511 可疑行）＋主库 slot_assignment_g6／target_set（卷映射）＋claim（文本）／evidence。
输出：
  script/008_6/batches/b<NNN>.tsv      每批 ≤500 条，含卷/章/claim_text/quote/机判六维，供人工逐条复核派单
  _g6.review_batch_b004              plan 索引（批号→卷→条数→文件→claim_id 范围）
卷映射：target_uid 形如 V-NNN→卷号去前导零；子节 SS-*→target_set.path 首段去前导零。
"""
import os, duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"          # claim / evidence
AUD = "04-现代研究文献/historical_claims_audit.duckdb"   # target_set
BATCH_IN = "008-6-b003-suspect-20261207"
BATCH_OUT = "008-6-b004-split-20261207"
OUTDIR = "script/008_6/batches"
SIZE = 500

os.makedirs(OUTDIR, exist_ok=True)

g6 = duckdb.connect(G6)
g6.execute("ATTACH '" + HC + "' AS h (READ_ONLY)")
g6.execute("ATTACH '" + AUD + "' AS a (READ_ONLY)")

# 1) 可疑行 + 卷/章映射
rows = g6.execute("""
with m as (
  select s.claim_id, s.verdict, s.judge_e, s.n_ent, s.n_hit, s.hit_rate, s.claim_len, s.quote_len,
    case when sa.target_uid like 'V-%' then try_cast(substr(sa.target_uid,3) as int)
         else try_cast(split_part(ts.path,'/',2) as int) end vol,
    case when sa.target_uid like 'V-%' then 0
         else try_cast(split_part(ts.path,'/',3) as int) end ch
  from suspect_b003 s join slot_assignment_g6 sa using(claim_id)
  left join a.target_set ts using(target_uid)
  where s.batch=? and s.suspect)
select claim_id,vol,coalesce(ch,0),verdict,judge_e,n_ent,n_hit,hit_rate,claim_len,quote_len
from m order by vol asc nulls last, ch, claim_id
""", [BATCH_IN]).fetchall()
print("待切分批:", len(rows))

# 2) 取 claim_text + 首条 quote（复用 b003 取法）
def fetch_chunks(ids, sql_tmpl):
    out = {}
    for i in range(0, len(ids), 5000):
        chunk = ids[i:i+5000]
        q = sql_tmpl.replace("__IDS__", ",".join(["?"]*len(chunk)))
        for r in g6.execute(q, chunk).fetchall():
            out[r[0]] = r[1]
    return out

ids = [r[0] for r in rows]
claim_text = fetch_chunks(ids,
    "select claim_id, claim_text from h.claim where claim_id in (__IDS__)")
# 首条 quote（每条 evidence 取 substr 600，按 evidence_id 序取首条）
first_quote = {}
for i in range(0, len(ids), 5000):
    chunk = ids[i:i+5000]
    q = ("select claim_id, quote from ("
         " select ce.claim_id, substr(e.quote,1,600) quote,"
         " row_number() over (partition by ce.claim_id order by ce.evidence_id) rn"
         " from h.claim_evidence ce join h.evidence e on ce.evidence_id=e.evidence_id"
         " where ce.claim_id in (__IDS__)) where rn=1")
    q = q.replace("__IDS__", ",".join(["?"]*len(chunk)))
    for cid, qt in g6.execute(q, chunk).fetchall():
        first_quote[cid] = qt or ""

def clean(x):
    return (x or "").replace("\t", " ").replace("\n", " ").replace("\r", " ")

# 3) 切批 + 落 tsv + 收集 plan
HDR = ["seq", "claim_id", "vol", "ch", "verdict", "judge_e", "n_ent", "n_hit",
       "hit_rate", "claim_len", "quote_len", "claim_text", "first_quote"]
plan = []
nb = 0
buf = []
def flush():
    global nb, buf
    if not buf:
        return
    nb += 1
    fn = f"b{nb:03d}.tsv"
    with open(os.path.join(OUTDIR, fn), "w", encoding="utf-8") as f:
        f.write("\t".join(HDR) + "\n")
        for rec in buf:
            f.write("\t".join(str(c) for c in rec) + "\n")
    plan.append([f"b{nb:03d}", buf[0][2], buf[0][3], buf[-1][2], buf[-1][3],
                 len(buf), fn, ";".join(buf[0][1:2]), ";".join(buf[-1][1:2])])
    buf = []

for idx, r in enumerate(rows, 1):
    cid, vol, ch, verdict, e, n_ent, n_hit, hit_rate, clen, qlen = r
    vtag = f"V{vol:02d}" if vol is not None else "V-??"
    # 卷边界断批：一批不跨卷（派单按卷复核）
    if buf and buf[-1][2] != vtag:
        flush()
    buf.append([idx, cid, vtag, ch, verdict,
                e, n_ent, n_hit, hit_rate, clen, qlen,
                clean(claim_text.get(cid, "")), clean(first_quote.get(cid, ""))])
    if len(buf) >= SIZE:
        flush()
flush()

# 4) 落 plan 表
g6.execute("DROP TABLE IF EXISTS review_batch_b004")
g6.execute("""CREATE TABLE review_batch_b004 (
  batch_id VARCHAR NOT NULL, vol_first VARCHAR, ch_first INT, vol_last VARCHAR, ch_last INT,
  n INT, file VARCHAR, first_claim VARCHAR, last_claim VARCHAR, dispatched BOOLEAN NOT NULL, batch VARCHAR NOT NULL)""")
g6.execute("DELETE FROM review_batch_b004 WHERE batch=?", [BATCH_OUT])
for p in plan:
    g6.execute("INSERT INTO review_batch_b004 VALUES (?,?,?,?,?,?,?,?,?,?,?)",
               [*p, False, BATCH_OUT])

# 5) 报告
print(f"切分完成：{nb} 批，{sum(p[5] for p in plan)} 条 → {OUTDIR}/")
byvol = {}
for p in plan:
    byvol.setdefault(p[1], 0)
    byvol[p[1]] += p[5]
print("按卷条数:", dict(sorted(byvol.items())))
print("最大批:", max(plan, key=lambda x: x[5])[0], max(p[5] for p in plan),
      "最小批:", min(p[5] for p in plan))
