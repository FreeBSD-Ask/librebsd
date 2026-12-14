# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
rows=rc.execute("SELECT id,title,source_url FROM reference WHERE title LIKE '%2014%' AND (title LIKE '%Melange%' OR title LIKE '%OpenBSD%' OR title LIKE '%Foundation%') ORDER BY CAST(id AS INTEGER)").fetchall()
print("2014 OpenBSD/Melange refs:", len(rows))
for r in rows: print(r[0], "|", r[1][:80], "|", (r[2] or "")[:60])
rc.close()
