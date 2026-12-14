"""【敏感写·已授权 A】补全 text_hash：为已导入 db_fulltext 源填 raw_source.text_hash=sha256(fulltext.content)。
catalog-only 原本无 text_hash；填内容哈希属正确元数据补全（使 T303 真比对 quote 与源文）。
仅当 text_hash 为空时填，不覆盖既有。写前后 guard。"""
import hashlib

import duckdb

CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
REF_DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
REFS = ["5788", "6201", "10300", "10355", "10389", "10395", "10405", "10406",
        "10552", "10584", "10730", "10756", "10784", "10912", "10970", "11034"]

ft = duckdb.connect(REF_DB, read_only=True)
con = duckdb.connect(CLAIM_DB)
updated = 0
for sid in REFS:
    c = ft.execute("SELECT content FROM fulltext WHERE reference_id=?", [sid]).fetchone()
    if not c:
        continue
    h = hashlib.sha256((c[0] or "").encode("utf-8")).hexdigest()
    srcid = "SRC-ref:" + sid
    n = con.execute(
        "UPDATE raw_source SET text_hash=? WHERE source_id=? AND (text_hash IS NULL OR text_hash='')",
        [h, srcid]).fetchone()  # UPDATE 返回改动行数? DuckDB 不返回; 用行前查
    # 回读确认
    cur = con.execute("SELECT text_hash FROM raw_source WHERE source_id=?", [srcid]).fetchone()
    if cur and cur[0] == h:
        updated += 1
ft.close()
con.close()
print("text_hash 补全确认:", updated, "/", len(REFS))