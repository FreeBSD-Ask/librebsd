# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
rows=rc.execute("SELECT id,title,source_url FROM reference WHERE source_url LIKE '%summerofcode%' OR title LIKE '%summerofcode%' OR title LIKE '%withgoogle%' ORDER BY CAST(id AS INT)").fetchall()
print("summerofcode refs:", len(rows))
for r in rows: print(" ",r[0],"|",r[1][:70],"|",(r[2] or "")[:80])
# also check ref 10082/10083 (Melange 2014 accepted projects) source types + fulltext presence
for rid in ['10082','10083']:
    ft=rc.execute("SELECT char_count FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("ref",rid,"fulltext len:", ft[0] if ft else 0)
rc.close()
