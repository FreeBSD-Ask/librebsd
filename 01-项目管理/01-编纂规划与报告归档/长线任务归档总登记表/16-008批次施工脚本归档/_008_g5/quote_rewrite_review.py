"""【敏感写·待审样张】11 条 QUOTE_ANOMALY 逐字改写审查表（只读，不写 evidence.quote）。
对每条：现 quote、源文最贴合逐字窗口(宽)、边界贴合率、分类、拟处置。
边界截断(MID_DIFF 高)→拟提完整源句；拼接/改写→标需人工或全文源。"""
import csv
import re
import unicodedata

import duckdb

REGISTRY = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
RECON = "script/_008_g5/reconciliation_g5.tsv"


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    return s.strip()


reg = {}
with open(REGISTRY, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r.get("source_db") and r.get("source_table"):
            reg[(r["source_db"], r["source_table"])] = r

evids = []
with open(RECON, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["diff_class"] == "QUOTE_ANOMALY":
            evids.append(r["evidence_id"])
ids_sql = ",".join("'" + e.replace("'", "''") + "'" for e in evids)

con = duckdb.connect(CLAIM_DB, read_only=True)
rows = con.execute(
    f"""SELECT ce.evidence_id, e.quote, e.source_id, r.source_db, r.source_table, r.local_pk
        FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        LEFT JOIN raw_source r ON r.source_id=e.source_id
        WHERE ce.evidence_id IN ({ids_sql})"""
).fetchall()
cols = ["evidence_id", "quote", "source_id", "source_db", "source_table", "local_pk"]
recs = [dict(zip(cols, r)) for r in rows]
con.close()

lc = {}


def get_text(rec):
    lp = reg.get((rec["source_db"], rec["source_table"]), {}).get("local_path")
    if not lp:
        return None
    if lp not in lc:
        lc[lp] = duckdb.connect(lp, read_only=True)
    rr = reg.get((rec["source_db"], rec["source_table"])) or {}
    tcol = rr.get("text_column") or "content"
    idcol = rr.get("id_column") or "reference_id"
    tbl = rr.get("text_table") or "fulltext"
    texpr = "coalesce(nullif(trim(body),''),subject)" if tcol == "body" else f"CAST({tcol} AS VARCHAR)"
    pk = re.sub(r"\s+", "", str(rec["local_pk"] or ""))
    got = lc[lp].execute(
        f"SELECT {texpr} FROM {tbl} WHERE regexp_replace(CAST({idcol} AS VARCHAR),'[[:space:]]','','g')=?",
        [pk]).fetchall()
    return got[0][0] if got else None


def best_window(qn, tn, frac):
    L = max(20, int(len(qn) * frac))
    return qn[:L] if qn[:L] in tn else ""


out = []
for rec in recs:
    q = rec["quote"] or ""
    text = get_text(rec) or ""
    qn, tn = norm(q), norm(text)
    if qn in tn:
        ratio, cls = 1.0, "VERBATIM(now?)"
    else:
        best = 0
        for frac in (1.0, 0.9, 0.75, 0.5, 0.25, 0.1):
            L = max(20, int(len(qn) * frac))
            if qn[:L] in tn:
                best = L
                break
        ratio = round(best / max(1, len(qn)), 3)
        cls = "TAIL(边界截断)" if ratio >= 0.9 else ("MID(中段差)" if ratio >= 0.5 else ("HEAD(头逐字后改)" if best > 0 else "UNANCHORED(跨源/拼合)"))
        win = tn[:best] if best else ""
    action = "可提完整源句逐字" if cls.startswith(("TAIL", "MID")) else "需人工或全文源(非简单边界)"
    out.append((rec["evidence_id"], cls, str(ratio), q[:120], text[:200], action))

cols_out = ["evidence_id", "class", "anchor_ratio", "current_quote_head", "source_card_head", "proposed_action"]
with open("script/_008_g5/quote_rewrite_review.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\t".join(cols_out) + "\n")
    for o in out:
        fh.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in o) + "\n")
for o in out:
    print(o[0], "|", o[1], "| ratio", o[2], "|", o[5])