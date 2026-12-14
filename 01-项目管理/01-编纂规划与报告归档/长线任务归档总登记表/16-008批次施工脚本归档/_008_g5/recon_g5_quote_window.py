"""T303 QUOTE_ANOMALY 逐字对照（只读）：对指定 evidence，从 claim 库取 quote 全文、从本地源文取 normalized 文本，
输出 quote 与源文中「最贴合窗口」并排，供人工判断应取哪段逐字引文。**不写 evidence.quote。**
用法：python recon_g5_quote_window.py EV-SUP-xxxx[,EV-SUP-yyyy...]
"""
import csv
import re
import sys
import unicodedata

import duckdb

REGISTRY = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
RECON = "script/_008_g5/reconciliation_g5.tsv"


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


evids = [x.strip() for x in sys.argv[1].split(",") if x.strip()]
ids_sql = ",".join("'" + e.replace("'", "''") + "'" for e in evids)

# 从 recon 取这些 evidence 的 source_id
src_of = {}
with open(RECON, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["evidence_id"] in evids:
            src_of[r["evidence_id"]] = r["source_id"]

con = duckdb.connect(CLAIM_DB, read_only=True)
rows = con.execute(
    f"""SELECT ce.evidence_id, e.quote, e.source_id, r.source_db, r.source_table,
               r.local_pk, r.text_column, r.local_path
        FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        LEFT JOIN raw_source r ON r.source_id=e.source_id
        WHERE ce.evidence_id IN ({ids_sql})"""
).fetchall()
cols = ["evidence_id", "quote", "source_id", "source_db", "source_table",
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


def best_window(qn, tn, width):
    """在 tn 中找与 qn 最贴合的长度 width 窗口（按字符重合度）。"""
    if len(tn) <= width:
        return tn
    best, best_score = tn[:width], -1
    qset = set(qn)
    step = max(1, width // 8)
    for i in range(0, len(tn) - width + 1, step):
        win = tn[i:i + width]
        score = sum(1 for c in win if c in qset)
        if score > best_score:
            best_score, best = score, win
    return best


for rec in recs:
    ev = rec["evidence_id"]
    q = rec["quote"] or ""
    text = get_text(rec)
    qn, tn = norm(q), norm(text or "")
    print("=" * 80)
    print(f"{ev}  src={rec['source_id']}  quote_len={len(q)}  src_text_len={len(tn)}")
    print("--- quote（库内现状，改写式）---")
    print(q)
    if tn:
        w = max(60, min(len(tn), len(qn) + 40))
        win = best_window(qn, tn, w)
        # 该窗口与 quote 的字符重合率
        overlap = sum(1 for c in set(qn) if c in set(win)) / max(1, len(set(qn)))
        print(f"--- 源文最贴合逐字窗口（重合率 {overlap:.2f}）---")
        print(win)
    else:
        print("（无源文）")
