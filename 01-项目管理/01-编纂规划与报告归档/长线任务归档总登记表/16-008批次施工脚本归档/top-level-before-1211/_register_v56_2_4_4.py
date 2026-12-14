# -*- coding: utf-8 -*-
"""008-3 T306/T307：V56.2.4.4 登记（BBN 产出 4.2BSD 网络实现直接祖本）。
水源锁 tag 008-3-V56-2-4-4-fill-20261209（CL-RM-499730）。引文自块 804#140 逐字截取。"""
import duckdb, datetime

HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CID = "CL-RM-499730"

ft = duckdb.connect(FT, read_only=True)
block = ft.execute("SELECT block_content FROM fulltext_blocks WHERE reference_id='804' AND block_index='140'").fetchone()[0]
ft.close()
start = block.index("The ease with which")
end = block.index("(DEC).") + len("(DEC).")
quote = block[start:end]

now = datetime.datetime.now().isoformat(timespec="seconds")
con = duckdb.connect(HC)
try:
    mx = con.execute("SELECT max(evidence_id) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0]
    eid = "EV-DB-%06d" % (int(mx.split("-")[-1]) + 1)
    con.execute("BEGIN")
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [CID]).fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
    con.execute("""INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, event_date)
                   VALUES (?, 'SRC-ref:804', 'ref804#140', ?, 'en', '1988')""", [eid, quote])
    con.execute("""INSERT INTO claim (claim_id, claim_text, evidence_level, status, wording_gate, created_by, created_at)
                   VALUES (?, 'BBN 产出了 4.2BSD 网络实现的直接祖本：伯克利网络代码的直接前身由承包方 Bolt Beranek and Newman 完成。', 'L3','supported','技术文档／论文明确说明','008-3', ?)""", [CID, now])
    con.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role) VALUES (?,?,'primary')", [CID, eid])
    con.execute("COMMIT")
except Exception:
    con.execute("ROLLBACK"); raise
assert con.execute("SELECT count(*), count(DISTINCT claim_id) FROM claim WHERE claim_id=?", [CID]).fetchone() == (1, 1)
assert con.execute("SELECT quote FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == quote
print("registered", CID, eid, "quote len", len(quote))
con.close()
