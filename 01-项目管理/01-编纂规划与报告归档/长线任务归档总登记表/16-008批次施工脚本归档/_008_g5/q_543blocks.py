# -*- coding: utf-8 -*-
"""只读：查 fulltext_blocks 中 ref 10112 / 11490 的块，定位引文所在 block_index。"""
import duckdb

rc = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
print("TABLES:", [r[0] for r in rc.execute("SHOW TABLES").fetchall()])
print()
for rid in ["10112", "11490"]:
    print("=" * 25, "ref", rid)
    rows = rc.execute(
        "SELECT block_index, SUBSTR(block_content,1,200) FROM fulltext_blocks WHERE reference_id=? ORDER BY block_index",
        [rid]).fetchall()
    for r in rows:
        print(r[0], "|", (r[1] or "").replace("\n", " "))
rc.close()
