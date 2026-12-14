# -*- coding: utf-8 -*-
import duckdb
con = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
r = con.execute("SELECT content FROM fulltext WHERE reference_id=11490").fetchone()
c = r[0]
print("=== ref11490 content repr (first 700) ===")
print(repr(c[:700]))
con.close()
