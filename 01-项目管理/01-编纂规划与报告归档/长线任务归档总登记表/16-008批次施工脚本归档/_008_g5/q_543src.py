# -*- coding: utf-8 -*-
"""只读：查三条源的 raw_source 类型与 fulltext 情况。"""
import duckdb

con = duckdb.connect("04-现代研究文献/historical_claims.duckdb", read_only=True)
for sid in ["SRC-youtube:tnqnMN6XOUA", "SRC-rowmine:freebsd-advocacy.messages.829071", "SRC-ref:11490"]:
    print("=" * 20, sid)
    r = con.execute(
        "SELECT source_type, title, provenance_url, author, source_date, reliability_grade FROM raw_source WHERE source_id=?",
        [sid]).fetchone()
    print("raw_source:", r)
con.close()

rc = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
for rid in ["11490", "10112", "11538"]:
    print("=" * 20, "ref", rid)
    r = rc.execute("SELECT reference_id, LENGTH(COALESCE(content,'')) FROM fulltext WHERE reference_id=?", [rid]).fetchone()
    print("fulltext len:", r)
    rr = rc.execute('SELECT id, title, source_type, url FROM "references" WHERE id=?', [rid]).fetchone()
    print("references:", rr)
rc.close()
