"""只读：对 3 条 NEAR 显示源文最佳匹配窗口与 quote 的差异（供精确对齐）。"""
import csv
import re
import unicodedata

import duckdb

REG = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
TARGETS = ["EV-SUP-003001", "EV-SUP-000233", "EV-SUP-002159", "EV-SUP-002592"]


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
q = ",".join("'" + i + "'" for i in TARGETS)
rows = con.execute(
    f"""SELECT e.evidence_id,e.source_id,e.quote,r.source_db,r.source_table,r.local_pk
        FROM evidence e LEFT JOIN raw_source r ON r.source_id=e.source_id
        WHERE e.evidence_id IN ({q}) ORDER BY e.evidence_id"""
).fetchall()
con.close()

lc = {}
for ev, sid, quote, sdb, stab, pk in rows:
    rr = reg.get((sdb, stab), {})
    lp = rr.get("local_path")
    if lp not in lc:
        lc[lp] = duckdb.connect(lp, read_only=True)
    tcol = rr.get("text_column") or "content"
    got = lc[lp].execute(
        f"SELECT CAST({tcol} AS VARCHAR) FROM {rr.get('text_table','fulltext')} WHERE regexp_replace(CAST({rr.get('id_column','reference_id')} AS VARCHAR),'[[:space:]]','','g')=?",
        [str(pk)]).fetchall()
    src = norm(got[0][0]) if got else ""
    qn = norm(quote)
    # 用 quote 中段 18 字 needle 定位
    needle = qn[len(qn) // 3:len(qn) // 3 + 18]
    idx = src.find(needle)
    print("\n===", ev, sid, "===")
    print("QUOTE:", qn)
    print("needle:", repr(needle), "idx=", idx)
    if idx >= 0:
        print("SRC 窗口:", src[max(0, idx - 80):idx + len(qn) + 80])
    else:
        # 退化：找 quote 前 16 字
        n2 = qn[:16]
        i2 = src.find(n2)
        print("前16字:", repr(n2), "idx=", i2)
        if i2 >= 0:
            print("SRC 窗口:", src[max(0, i2 - 40):i2 + len(qn) + 80])
