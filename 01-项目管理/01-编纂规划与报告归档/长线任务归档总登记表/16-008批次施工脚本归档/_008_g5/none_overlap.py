"""只读：对 26 NONE quote 计算与源文的 20-gram 重合率，分近逐字(>=0.80)/部分(0.3-0.8)/真非逐字(<0.3)。"""
import csv
import re
import unicodedata

import duckdb

REG = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
ids = [l.strip() for l in open("script/_008_g5/none_ids.txt", encoding="utf-8") if l.strip()]


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    return re.sub(r"\s+", " ", s).strip()


reg = {}
for r in csv.DictReader(open(REG, encoding="utf-8"), delimiter="\t"):
    if r.get("source_db") and r.get("source_table"):
        reg[(r["source_db"], r["source_table"])] = r

con = duckdb.connect(CLAIM_DB, read_only=True)
q = ",".join("'" + i + "'" for i in ids)
rows = con.execute(
    f"""SELECT e.evidence_id,e.source_id,e.quote,r.source_db,r.source_table,r.local_pk
        FROM evidence e LEFT JOIN raw_source r ON r.source_id=e.source_id
        WHERE e.evidence_id IN ({q}) ORDER BY e.evidence_id"""
).fetchall()
con.close()

lc = {}
cache = {}


def get_text(rec):
    lp = reg.get((rec[3], rec[4]), {}).get("local_path")
    if not lp:
        return ""
    key = (lp, rec[5])
    if key in cache:
        return cache[key]
    if lp not in lc:
        lc[lp] = duckdb.connect(lp, read_only=True)
    rr = reg[(rec[3], rec[4])]
    tcol = rr.get("text_column") or "content"
    got = lc[lp].execute(
        f"SELECT CAST({tcol} AS VARCHAR) FROM {rr.get('text_table','fulltext')} WHERE regexp_replace(CAST({rr.get('id_column','reference_id')} AS VARCHAR),'[[:space:]]','','g')=?",
        [str(rec[5])]).fetchall()
    t = norm(got[0][0]) if got else ""
    cache[key] = t
    return t


def shingle_overlap(qq, src, k=20):
    if not src:
        return -1.0
    if len(qq) < k:
        return 1.0 if qq in src else 0.0
    sh = [qq[i:i + k] for i in range(len(qq) - k + 1)]
    hit = sum(1 for s in sh if s in src)
    return hit / len(sh)


out = []
for rec in rows:
    qn = norm(rec[2])
    tn = get_text(rec)
    ov = shingle_overlap(qn, tn)
    if ov < 0:
        band = "SRC_EMPTY"
    elif ov >= 0.8:
        band = "NEAR"
    elif ov >= 0.3:
        band = "PART"
    else:
        band = "FAR"
    out.append((rec[0], rec[1], round(ov, 3), band, (rec[2] or "")[:60]))
    print("%-16s %-6s ov=%-6s %-40s %s" % (rec[0], band, round(ov, 3), rec[1], (rec[2] or "")[:50].replace("\n", " ")))

from collections import Counter
print("\n分布:", Counter(o[3] for o in out))
with open("script/_008_g5/none_overlap.tsv", "w", encoding="utf-8", newline="\n") as fh:
    fh.write("evidence_id\tsource_id\toverlap\tband\tquote_head\n")
    for o in out:
        fh.write("\t".join(str(x) for x in o) + "\n")
