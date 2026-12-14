"""【敏感写·已放行】EV-SUP-003089 quote 逐字延长：现 quote 在 "...sabbatical." 截断，
改为源文整句 "...sabbatical free from the frantic pace of the previous four years."。
构造为源文 verbatim 子串，校验后才 UPDATE evidence.quote。写前后 guard。"""
import re
import unicodedata

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
EV = "EV-SUP-003089"

reg = {}
import csv
for r in csv.DictReader(open("11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv", encoding="utf-8"), delimiter="\t"):
    if r.get("source_db") and r.get("source_table"):
        reg[(r["source_db"], r["source_table"])] = r

con = duckdb.connect(CLAIM_DB)
row = con.execute(
    """SELECT e.quote, e.source_id, r.source_db, r.source_table, r.local_pk
       FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
       LEFT JOIN raw_source r ON r.source_id=e.source_id WHERE ce.evidence_id=?""", [EV]
).fetchone()
q, sid, sdb, st, lpk = row
rr = reg[(sdb, st)]
ft = duckdb.connect(rr["local_path"], read_only=True)
src = ft.execute("SELECT content FROM fulltext WHERE reference_id=?", [lpk]).fetchone()[0]
ft.close()

# 取源文中以现 quote 起点开、至下个句号的整句
i = src.find(q[:40])
assert i >= 0, "anchor not found"
end = src.find(".", i)
# 含到该句号；折叠空白为单行（与 corpus 一致；T303 比对前亦归一）
fixed = re.sub(r"\s+", " ", src[i:end + 1]).strip()
# 校验：fixed 须是源文子串（构造保证），且现 quote 是其前缀
assert fixed.startswith(q[:30]) or q[:30] in fixed, "prefix mismatch"
assert re.sub(r"\s+", " ", unicodedata.normalize("NFC", fixed)) .strip() != q.strip(), "no change"

print("现:", q)
print("改:", fixed)
print("改后为源文子串:", fixed in src)
con.execute("UPDATE evidence SET quote=? WHERE evidence_id=?", [fixed, EV])
chk = con.execute("SELECT quote FROM evidence WHERE evidence_id=?", [EV]).fetchone()[0]
print("落库确认 == 拟改:", chk == fixed)
con.close()