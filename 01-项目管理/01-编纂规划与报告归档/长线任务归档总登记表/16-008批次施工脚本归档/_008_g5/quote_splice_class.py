"""QUOTE_ANOMALY 省略号拼合分类（只读）：按 …/... 拆分 quote，逐段核是否在源文逐字出现。
分类：ALL_PARTS_VERBATIM(合法拼合,无须改)／PARTIAL(部分段逐字)／NONE(改写或错源)。
输出 quote_splice_class.tsv。"""
import csv
import re
import unicodedata

import duckdb

REG = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
RECON = "script/_008_g5/reconciliation_g5.tsv"


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    return s.strip()


reg = {}
for r in csv.DictReader(open(REG, encoding="utf-8"), delimiter="\t"):
    if r.get("source_db") and r.get("source_table"):
        reg[(r["source_db"], r["source_table"])] = r

evids = [r["evidence_id"] for r in csv.DictReader(open(RECON, encoding="utf-8"), delimiter="\t")
         if r["diff_class"] == "QUOTE_ANOMALY"]
ids = ",".join("'" + e.replace("'", "''") + "'" for e in evids)
con = duckdb.connect(CLAIM_DB, read_only=True)
rows = con.execute(
    f"""SELECT ce.evidence_id,e.quote,e.source_id,r.source_db,r.source_table,r.local_pk
        FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        LEFT JOIN raw_source r ON r.source_id=e.source_id WHERE ce.evidence_id IN ({ids})"""
).fetchall()
con.close()

lc = {}
def get_text(rec):
    lp = reg.get((rec[3], rec[4]), {}).get("local_path")
    if not lp:
        return ""
    if lp not in lc:
        lc[lp] = duckdb.connect(lp, read_only=True)
    rr = reg[(rec[3], rec[4])]
    tcol = rr.get("text_column") or "content"
    got = lc[lp].execute(f"SELECT CAST({tcol} AS VARCHAR) FROM {rr.get('text_table','fulltext')} WHERE regexp_replace(CAST({rr.get('id_column','reference_id')} AS VARCHAR),'[[:space:]]','','g')=?", [str(rec[5])]).fetchall()
    return got[0][0] if got else ""

out = []
for rec in rows:
    q = rec[1] or ""
    tn = norm(get_text(rec))
    # 拆分 …/...
    parts = [p for p in re.split(r"…|\.\.\.", norm(q)) if len(p.strip()) >= 15]
    if not parts:
        out.append((rec[0], "NO_PARTS", "0", "0")); continue
    ver = sum(1 for p in parts if p.strip() in tn)
    if ver == len(parts):
        cls = "ALL_PARTS_VERBATIM"
    elif ver > 0:
        cls = "PARTIAL"
    else:
        cls = "NONE"
    out.append((rec[0], cls, str(ver), str(len(parts))))

from collections import Counter
c = Counter(o[1] for o in out)
print("QUOTE_ANOMALY 拼合分类:", dict(c), "合计", len(out))
for o in out:
    print(" ", o[0], o[1], "%s/%s 段逐字" % (o[2], o[3]))
with open("script/_008_g5/quote_splice_class.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("evidence_id\tclass\tverbatim_parts\ttotal_parts\n")
    for o in out:
        fh.write("\t".join(o) + "\n")