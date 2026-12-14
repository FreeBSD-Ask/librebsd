# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("ref 11500:", rc.execute("SELECT id,title,author,year,source_url FROM reference WHERE id='11500'").fetchone())
ft=rc.execute("SELECT content FROM fulltext WHERE reference_id='11500'").fetchone()
c=ft[0] if ft else ""
print("ft len:", len(c))
Q="If you have friends in your university who are interested in OpenBSD and security stuff, please let them know about OpenBSD's GSOC for this year"
print("quote in ft:", Q in c)
print("ft head:", repr(c[:150]))
print("true max id now:", rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone())
rc.close()
c2=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("rs 11500:", c2.execute("SELECT source_id,source_type,source_date,provenance_url,created_at FROM raw_source WHERE source_id='SRC-ref:11500'").fetchone())
print("claim 499741:", c2.execute("SELECT claim_id,created_by,evidence_link_status FROM claim WHERE claim_id='CL-RM-499741'").fetchone())
c2.close()
