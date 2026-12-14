"""只读：导出当前 27 NONE quote 明细（evidence_id/source_id/quote 长度与正文），供逐条判源。"""
import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
ids = [l.strip() for l in open("script/_008_g5/none_ids.txt", encoding="utf-8") if l.strip()]
print("NONE:", len(ids))
con = duckdb.connect(CLAIM_DB, read_only=True)
q = ",".join("'" + i + "'" for i in ids)
rows = con.execute(
    f"SELECT evidence_id,source_id,length(quote),quote FROM evidence WHERE evidence_id IN ({q}) ORDER BY evidence_id"
).fetchall()
con.close()
for ev, sid, ln, qt in rows:
    print("\n---", ev, "|", sid, "| len=", ln)
    print("   ", (qt or "").replace("\n", " ")[:320])
