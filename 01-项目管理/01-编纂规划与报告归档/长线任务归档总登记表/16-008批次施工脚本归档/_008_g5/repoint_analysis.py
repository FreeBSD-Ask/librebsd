"""UNANCHORED/错源重指分析（只读）：对 QUOTE_ANOMALY 中 NONE 类，取 quote 区分性子串，
在 references_fulltext 全域检索，报告命中 ref（排除原挂 ref）。用于识别「挂错源」可重指。
输出 repoint_candidates.tsv。**只读，不改 source_id。**"""
import csv
import re
import unicodedata

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLASS = "script/_008_g5/quote_splice_class.tsv"


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    return re.sub(r"\s+", " ", s).strip()


# NONE 类 evidence
none_ev = []
for r in csv.DictReader(open(CLASS, encoding="utf-8"), delimiter="\t"):
    if r["class"] == "NONE":
        none_ev.append(r["evidence_id"])
none_ev = sorted(set(none_ev))
print("NONE evidence:", len(none_ev))

con = duckdb.connect(CLAIM_DB, read_only=True)
ids = ",".join("'" + e.replace("'", "''") + "'" for e in none_ev)
rows = con.execute(
    f"""SELECT ce.evidence_id,e.quote,e.source_id
        FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        WHERE ce.evidence_id IN ({ids})"""
).fetchall()
con.close()
# 去重 evidence
qinfo = {}
for ev, q, sid in rows:
    qinfo[ev] = (q, sid)

ft = duckdb.connect(REF_DB, read_only=True)
out = []
for ev in none_ev:
    q, sid = qinfo.get(ev, ("", ""))
    qn = norm(q)
    orig = sid.split(":")[1] if ":" in sid else ""
    # 取 45 字子串作检索键
    sub = qn[:45]
    cands = []
    if len(sub) >= 25:
        got = ft.execute("SELECT reference_id FROM fulltext WHERE content LIKE ? LIMIT 8", ["%" + sub + "%"]).fetchall()
        cands = [str(g[0]) for g in got]
    cand_excl = [c for c in cands if c != orig]
    out.append((ev, orig, ",".join(cands), ",".join(cand_excl)))

found = sum(1 for o in out if o[3])
print("有他源候选:", found, "/", len(out))
for o in out:
    print(" ", o[0], "原=" + o[1], "命中=" + o[2][:50])
with open("script/_008_g5/repoint_candidates.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("evidence_id\torig_ref\tall_hits\trepoint_candidates\n")
    for o in out:
        fh.write("\t".join(o) + "\n")