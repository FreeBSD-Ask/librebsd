"""【敏感写·授权 A】EV-SUP-003106 quote 去句尾多余句号（11034 页该行是标题无句号）。
校验改后为源文子串才写。plain UPDATE（R69 证 quote 列不受入向 FK 拦）。"""
import re
import unicodedata

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
EV = "EV-SUP-003106"
OLD = "Organizations that funded the CSRG with grants, gifts, personnel, and/or hardware."
NEW = "Organizations that funded the CSRG with grants, gifts, personnel, and/or hardware"

con = duckdb.connect(CLAIM_DB)
cur = con.execute("SELECT quote FROM evidence WHERE evidence_id=?", [EV]).fetchone()
print("现:", cur[0][:80] if cur else None)
src = duckdb.connect(REF_DB, read_only=True).execute(
    "SELECT content FROM fulltext WHERE reference_id=?", ["11034"]).fetchone()[0]
ok = NEW in src
print("NEW 为源文子串:", ok)
assert ok, "NEW 非源文子串，停"
con.execute("UPDATE evidence SET quote=? WHERE evidence_id=?", [NEW, EV])
chk = con.execute("SELECT quote FROM evidence WHERE evidence_id=?", [EV]).fetchone()[0]
print("落库确认:", chk == NEW)
con.close()