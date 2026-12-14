# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
for rid in ['11484','11487','11488','11490']:
    print(rid, rc.execute("SELECT source_tier,format FROM reference WHERE id=?", [rid]).fetchone())
print("distinct source_tier:", [r[0] for r in rc.execute("SELECT DISTINCT source_tier FROM reference").fetchall()][:20])
rc.close()
