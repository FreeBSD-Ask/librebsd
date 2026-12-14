# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
for rid in ['11486','10125','10123']:
    ft=rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("==== ref",rid,"len",len(ft[0]) if ft else 0)
    if ft: print(ft[0][:900])
    print()
rc.close()
