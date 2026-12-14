# -*- coding: utf-8 -*-
"""008-3 T306/T307 登记：RFC 1094（ref2704）入 claim 库并建 evidence/claim/link。
写库已获 ykla 2026-12-09 明示授权（联网查证写库）；水位锁 tag 008-3-V56-2-4-1-fill-20261209，
本批占 CL-RM-499698。引文自 fulltext_blocks 逐字取出。"""
import duckdb, datetime

HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"

ft = duckdb.connect(FT, read_only=True)
quote = ft.execute("SELECT block_content FROM fulltext_blocks WHERE reference_id='2704' AND block_index='4'").fetchone()[0]
ft.close()

now = datetime.datetime.now().isoformat(timespec="seconds")
con = duckdb.connect(HC)
try:
    con.execute("BEGIN TRANSACTION")
    # 断言 id 未被占用
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id='CL-RM-499698'").fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id='EV-DB-003881'").fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM raw_source WHERE source_id='SRC-REF-RFC1094'").fetchone()[0] == 0
    con.execute("""INSERT INTO raw_source
        (source_id, namespace, source_table, local_pk, title, source_type, carrier, source_layer,
         source_date, date_precision, author, organization, first_hand, contemporary,
         provenance_url, acquired_at)
        VALUES ('SRC-REF-RFC1094','references_fulltext','references','2704',
         'NFS: Network File System Protocol Specification (RFC 1094)','official_doc','txt',3,
         '1989','year','Sun Microsystems','Sun Microsystems',false,true,
         'https://docs-archive.freebsd.org/44doc/psd/27.nfsrfc/paper.html', ?)""", [now])
    con.execute("""INSERT INTO evidence
        (evidence_id, source_id, anchor, quote, quote_lang, event_date)
        VALUES ('EV-DB-003881','SRC-REF-RFC1094','ref2704#4', ?,'en','1989')""", [quote])
    con.execute("""INSERT INTO claim
        (claim_id, claim_text, evidence_level, status, wording_gate, created_by, created_at)
        VALUES ('CL-RM-499698',
         'NFS 协议规范以 RFC 1094 公开刊布：Sun 以标准 ARPA RFC 形式说明该协议正被其与多方使用；协议被设计为独立于机器、操作系统、网络体系结构与传输协议，并已有从个人计算机到超级计算机的多种实现。',
         'L3','supported','技术文档／论文明确说明','008-3', ?)""", [now])
    con.execute("""INSERT INTO claim_evidence (claim_id, evidence_id, role)
        VALUES ('CL-RM-499698','EV-DB-003881','primary')""")
    con.execute("COMMIT")
except Exception as e:
    con.execute("ROLLBACK")
    raise
# 独立断言
rows = con.execute("SELECT count(*), count(DISTINCT claim_id) FROM claim WHERE claim_id='CL-RM-499698'").fetchone()
assert rows[0] == rows[1] == 1, rows
ev = con.execute("SELECT quote FROM evidence WHERE evidence_id='EV-DB-003881'").fetchone()[0]
assert ev == quote, "quote 非逐字"
print("registered: CL-RM-499698 / EV-DB-003881 / SRC-REF-RFC1094; quote len", len(quote))
con.close()
