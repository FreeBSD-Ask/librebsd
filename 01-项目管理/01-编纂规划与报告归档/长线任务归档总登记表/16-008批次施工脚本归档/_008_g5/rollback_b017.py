# -*- coding: utf-8 -*-
"""回滚 b017 误挂：删除 claim CL-RM-499734 / evidence EV-SUP-005696 / claim_evidence 链接。
只删本批新建、且确认挂在 11491（Melange 错源）上的件。"""
import duckdb
DB="04-现代研究文献/historical_claims.duckdb"
c=duckdb.connect(DB)
# 确认 claim 是我新建（created_by 标记）
row=c.execute("SELECT claim_id,created_by,claim_text FROM claim WHERE claim_id='CL-RM-499734'").fetchone()
print("claim:", row[0], "| created_by:", row[1])
print("text head:", row[2][:50])
ev=c.execute("SELECT evidence_id,source_id,extracted_by FROM evidence WHERE evidence_id='EV-SUP-005696'").fetchone()
print("ev:", ev[0], "| source:", ev[1], "| by:", ev[2])
assert row[1]=="supp-V68-b017-20261209", "created_by 非本批，停止"
assert ev[2]=="supp-V68-b017-20261209", "evidence 非本批，停止"
c.execute("DELETE FROM claim_evidence WHERE claim_id='CL-RM-499734' AND evidence_id='EV-SUP-005696'")
print("claim_evidence 删:", c.execute("SELECT count(*) FROM claim_evidence WHERE claim_id='CL-RM-499734'").fetchone()[0])
c.execute("DELETE FROM evidence WHERE evidence_id='EV-SUP-005696' AND extracted_by='supp-V68-b017-20261209'")
c.execute("DELETE FROM claim WHERE claim_id='CL-RM-499734' AND created_by='supp-V68-b017-20261209'")
c.execute("DELETE FROM raw_source WHERE source_id='SRC-ref:11491' AND source_type='mailing_list' AND source_date='2014-03-13' AND created_at LIKE '2026-12-09%'")
print("residual claim:", c.execute("SELECT count(*) FROM claim WHERE claim_id='CL-RM-499734'").fetchone()[0])
print("residual ev:", c.execute("SELECT count(*) FROM evidence WHERE evidence_id='EV-SUP-005696'").fetchone()[0])
c.close()
print("== max reference id now ==")
rc=duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",read_only=True)
print(rc.execute("SELECT max(id) FROM reference").fetchone()[0])
# show around 11491
for r in rc.execute("SELECT id,title FROM reference WHERE id BETWEEN 11488 AND 11495 ORDER BY id").fetchall():
    print(r[0], r[1][:70])
rc.close()
