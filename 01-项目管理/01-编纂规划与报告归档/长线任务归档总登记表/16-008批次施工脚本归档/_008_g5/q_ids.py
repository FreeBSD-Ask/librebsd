# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("id type:", rc.execute("SELECT typeof(id) FROM reference LIMIT 1").fetchone())
print("true max numeric id:", rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone())
print("count 11484-11495:")
for r in rc.execute("SELECT id,title FROM reference WHERE CAST(id AS INTEGER) BETWEEN 11484 AND 11495 ORDER BY CAST(id AS INTEGER)").fetchall():
    print(" ", r[0], r[1][:70])
# confirm 11491 melange intact
print("11491:", rc.execute("SELECT id,title,source_url FROM reference WHERE id='11491'").fetchone())
# fulltext 11491
print("ft11491:", rc.execute("SELECT reference_id,char_count FROM fulltext WHERE reference_id='11491'").fetchone())
rc.close()
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("raw_source 11491:", c.execute("SELECT source_id,source_type,source_date FROM raw_source WHERE source_id='SRC-ref:11491'").fetchone())
c.close()
