# -*- coding: utf-8 -*-
"""只读：在 ref 10112 / 11538 全文里找转化相关原句。"""
import duckdb, re

rc = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
for rid in ["10112", "11538", "11490"]:
    txt = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()[0]
    print("=" * 30, "ref", rid, "len", len(txt))
    for kw in ["many", "Many", "gone on", "developers", "committer", "contributor", "contributors"]:
        for m in re.finditer(kw, txt):
            s = max(0, m.start() - 150); e = min(len(txt), m.end() + 150)
            print(f"  [{kw}] ...{txt[s:e]}...")
            break
rc.close()
