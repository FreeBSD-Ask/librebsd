# -*- coding: utf-8 -*-
import duckdb
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("ref 11501:", rc.execute("SELECT id,title,source_tier,format,source_url FROM reference WHERE id='11501'").fetchone())
ft=rc.execute("SELECT content FROM fulltext WHERE reference_id='11501'").fetchone()[0]
Q="If you have friends in your university who are interested in OpenBSD and security stuff, please let them know about OpenBSD's GSOC for this year"
print("quote in ft:", Q in ft)
rc.close()
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("rs:", c.execute("SELECT source_id,source_type,source_date,provenance_url FROM raw_source WHERE source_id='SRC-ref:11501'").fetchone())
print("claim:", c.execute("SELECT claim_id,status,evidence_level FROM claim WHERE claim_id='CL-RM-499743'").fetchone())
print("ev:", c.execute("SELECT evidence_id,source_id,event_date FROM evidence WHERE evidence_id='EV-SUP-005701'").fetchone())
c.close()
