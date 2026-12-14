# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
for rid in [11486,11487,11488,11489,11490]:
    r = con.execute("SELECT id,title,author,year,source_url FROM reference WHERE id=?", [rid]).fetchone()
    ft = con.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("== ref", rid, "|", (r[1] if r else "MISSING"), "|", (r[2] if r else ""), "|", (r[3] if r else ""))
    if r: print("   url:", (r[4] or "")[:100])
    print("   ftlen:", len(ft[0]) if ft else 0)
con.close()
