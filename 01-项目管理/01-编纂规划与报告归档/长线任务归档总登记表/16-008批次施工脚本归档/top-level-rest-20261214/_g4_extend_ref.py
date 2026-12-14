#!/usr/bin/env python3
"""008-4 T307 摘录补齐后同步四表：reference（size/sha）→ fulltext → fulltext_blocks → raw_source（content_hash/text_hash）。

用法：python script/_g4_extend_ref.py <ref_id> <file_rel>
只更新既有 ref，不新建；块重建为“按文件重切”，既有块序不变（只追加时）。
"""
import hashlib
import sys
from datetime import datetime

import duckdb

ROOT = r"D:\librebsd"
REF_DB = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
NOW = datetime.now().isoformat(timespec="seconds")


def main(ref_id, file_rel):
    data = open(ROOT + "\\" + file_rel.replace("/", "\\"), "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    text = data.decode("utf-8")
    n = len(data)
    paras = [p.strip() for p in text.split("\n\n")]
    blocks = [p for p in paras if p and not p.startswith("#")]

    con = duckdb.connect(REF_DB)
    con.execute("BEGIN")
    con.execute("UPDATE reference SET file_size=?, sha256=?, updated_at=? WHERE id=?", [n, sha, NOW, ref_id])
    con.execute("UPDATE fulltext SET content=?, char_count=?, extracted_at=? WHERE reference_id=?",
                [text, len(text), NOW, ref_id])
    con.execute("DELETE FROM fulltext_blocks WHERE reference_id=?", [ref_id])
    for bi, p in enumerate(blocks):
        con.execute("INSERT INTO fulltext_blocks (reference_id,block_index,block_index_raw,block_type,"
                    "block_level,block_content,char_offset_start) VALUES (?,?,?,?,?,?,?)",
                    [ref_id, str(bi), str(bi), "text", "0.0", p, text.find(p)])
    con.execute("COMMIT")
    con.close()

    con = duckdb.connect(CLAIM_DB)
    con.execute("BEGIN")
    con.execute("UPDATE raw_source SET content_hash=?, text_hash=?, updated_at=? WHERE source_id=?",
                [sha, hashlib.sha256(text.encode()).hexdigest(), NOW, f"SRC-ref:{ref_id}"])
    con.execute("COMMIT")
    con.close()
    print("synced ref", ref_id, "blocks", len(blocks), "sha", sha[:12])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
