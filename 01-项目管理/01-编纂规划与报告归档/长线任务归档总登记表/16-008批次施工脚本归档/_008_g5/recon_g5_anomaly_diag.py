"""T303 QUOTE_ANOMALY 只读诊断（11 条）：重取引文与本地源文，量化引文在源文中的前缀贴合度，
分类为 尾部差异/中段差异/改写未锚定，产出核查台账。**不写库、不改 evidence.quote。**"""
import csv
import re
import unicodedata

import duckdb

REGISTRY = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
RECON = "script/_008_g5/reconciliation_g5.tsv"
OUT = "script/_008_g5/recon_g5_anomaly_diag.tsv"


def norm(s):
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    return s.strip()


def load_registry():
    reg = {}
    with open(REGISTRY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("source_db") and r.get("source_table"):
                reg[(r["source_db"], r["source_table"])] = r
    return reg


evids = []
with open(RECON, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["diff_class"] == "QUOTE_ANOMALY":
            evids.append((r["claim_id"], r["evidence_id"]))
ids_sql = ",".join("'" + e.replace("'", "''") + "'" for _, e in evids)

con = duckdb.connect(CLAIM_DB, read_only=True)
rows = con.execute(
    f"""SELECT ce.claim_id, ce.evidence_id, e.quote, e.source_id,
               r.source_db, r.source_table, r.local_pk, r.text_column, r.local_path
        FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        LEFT JOIN raw_source r ON r.source_id=e.source_id
        WHERE ce.evidence_id IN ({ids_sql})"""
).fetchall()
cols = ["claim_id", "evidence_id", "quote", "source_id", "source_db", "source_table",
        "local_pk", "text_column", "local_path"]
recs = [dict(zip(cols, r)) for r in rows]
con.close()

reg = load_registry()
local_cons = {}


def get_text(rec):
    lp = rec["local_path"]
    if not lp:
        return None
    if lp not in local_cons:
        local_cons[lp] = duckdb.connect(lp, read_only=True)
    rr = reg.get((rec["source_db"], rec["source_table"])) or {}
    idcol = rr.get("id_column") or "id"
    tcol = rr.get("text_column") or rec["text_column"]
    tbl = rr.get("text_table") or rec["source_table"]
    if tcol == "body":
        texpr = "coalesce(nullif(trim(body), ''), subject)"
    elif tcol == "message_body":
        texpr = "coalesce(nullif(trim(message_body), ''), message_subject)"
    else:
        texpr = f"CAST({tcol} AS VARCHAR)"
    pk = re.sub(r"\s+", "", str(rec["local_pk"] or ""))
    got = local_cons[lp].execute(
        f"SELECT {texpr} FROM {tbl} WHERE regexp_replace(CAST({idcol} AS VARCHAR),'[[:space:]]','','g')=?", [pk]
    ).fetchall()
    return got[0][0] if got else None


def classify(qn, tn):
    if not qn or not tn:
        return 0.0, "EMPTY"
    if qn in tn:
        return 1.0, "VERBATIM(after-norm)"
    # 最长的、作为子串出现的引文前缀长度（从全长逐步缩短）
    lo, hi = 0, len(qn)
    best = 0
    # 二分太粗，直接按跨度试：先试全长，再试 90%/75%/50%/25%/最小20
    for frac in (1.0, 0.9, 0.75, 0.5, 0.25):
        L = max(20, int(len(qn) * frac))
        if L <= len(qn) and qn[:L] in tn:
            best = L
            break
    ratio = best / len(qn)
    if ratio >= 0.9:
        cls = "TAIL_DIFF"
    elif ratio >= 0.5:
        cls = "MID_DIFF"
    elif best > 0:
        cls = "HEAD_ONLY"
    else:
        cls = "UNANCHORED"
    return round(ratio, 3), cls


out = []
for rec in recs:
    q = rec["quote"] or ""
    text = get_text(rec)
    qn, tn = norm(q), norm(text or "")
    ratio, cls = classify(qn, tn)
    out.append({
        "claim_id": rec["claim_id"], "evidence_id": rec["evidence_id"],
        "source_id": rec["source_id"] or "", "quote_len": len(q or ""),
        "anchor_ratio": ratio, "class": cls,
        "quote_head": (qn[:60]),
        "has_baseline": ("true" if tn else "false"),
    })

cols_out = ["claim_id", "evidence_id", "source_id", "quote_len", "anchor_ratio", "class", "quote_head", "has_baseline"]
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\t".join(cols_out) + "\n")
    for d in out:
        fh.write("\t".join(str(d[c]) for c in cols_out) + "\n")

from collections import Counter
print("rows", len(out), "class", dict(Counter(d["class"] for d in out)))
for d in out:
    print(d["evidence_id"], d["class"], d["anchor_ratio"], d["quote_len"], d["has_baseline"])