# -*- coding: utf-8 -*-
import duckdb
REFDB="04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
DB="04-现代研究文献/historical_claims.duckdb"
rc=duckdb.connect(REFDB,read_only=True)
print("ref 11491 count:", rc.execute("SELECT count(*) FROM reference WHERE id=11491").fetchone()[0])
print("ft 11491 count:", rc.execute("SELECT count(*) FROM fulltext WHERE reference_id=11491").fetchone()[0])
print("ft len:", rc.execute("SELECT char_count FROM fulltext WHERE reference_id=11491").fetchone()[0])
print("ft content head:", repr(rc.execute("SELECT content FROM fulltext WHERE reference_id=11491").fetchone()[0][:120]))
rc.close()
c=duckdb.connect(DB,read_only=True)
print("rs:", c.execute("SELECT source_id,source_type,source_date,provenance_url FROM raw_source WHERE source_id='SRC-ref:11491'").fetchone())
print("claim:", c.execute("SELECT claim_id,status,evidence_level FROM claim WHERE claim_id='CL-RM-499734'").fetchone())
print("ev:", c.execute("SELECT evidence_id,event_date,confidence,anchor FROM evidence WHERE evidence_id='EV-SUP-005696'").fetchone())
# verify quote continuity in stored fulltext
ft=rc2=duckdb.connect(REFDB,read_only=True).execute("SELECT content FROM fulltext WHERE reference_id=11491").fetchone()[0]
Q=("If you have friends in your university who are interested in OpenBSD and security stuff, please let them know about OpenBSD's GSOC for this year")
print("quote in stored ft:", Q in ft)
c.close()
