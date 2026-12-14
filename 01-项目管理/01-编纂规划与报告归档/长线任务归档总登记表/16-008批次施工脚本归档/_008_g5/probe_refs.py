"""只读：探查 NONE 涉及的 reference 源：title / text 长度 / 首 120 字，判空源或错挂。"""
import re
import unicodedata

import duckdb

FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
REF_IDS = ["6201", "2512", "10912", "11034", "2112", "55", "2714", "10029", "10147", "2083", "1575"]


def norm(s):
    if not s:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    return re.sub(r"\s+", " ", s).strip()


con = duckdb.connect(FT, read_only=True)
print("== fulltext 表列 ==")
cols = [r[0] for r in con.execute("SELECT column_name FROM duckdb_columns() WHERE table_name='fulltext'").fetchall()]
print("  ", cols)
for rid in REF_IDS:
    got = con.execute("SELECT length(content),substr(content,1,140) FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    if got:
        print("\n---", rid, "len=", got[0])
        print("   ", norm(got[1])[:140])
    else:
        print("\n---", rid, "NO FULLTEXT")
con.close()
