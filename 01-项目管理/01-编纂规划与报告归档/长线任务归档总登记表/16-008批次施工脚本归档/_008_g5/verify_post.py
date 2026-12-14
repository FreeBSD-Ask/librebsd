# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("claim 499743:", c.execute("SELECT claim_id,created_by,status,evidence_level FROM claim WHERE claim_id='CL-RM-499743'").fetchone())
print("ev 501:", c.execute("SELECT evidence_id,source_id,extracted_by FROM evidence WHERE evidence_id='EV-SUP-005701'").fetchone())
print("link:", c.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-499743' AND evidence_id='EV-SUP-005701'").fetchone())
print("rs 11501:", c.execute("SELECT source_id,source_type FROM raw_source WHERE source_id='SRC-ref:11501'").fetchone())
c.close()
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print("ref 11501:", rc.execute("SELECT id,title FROM reference WHERE id='11501'").fetchone())
rc.close()
