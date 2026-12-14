# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
c=rc.execute("SELECT content FROM fulltext WHERE reference_id='10063'").fetchone()[0]
import re
# find 2014 segment
for m in re.finditer(r'2014', c):
    s=max(0,m.start()-120); e=min(len(c),m.start()+260)
    print("...",c[s:e].replace("\n"," "),"...")
    print("----")
rc.close()
