#!/usr/bin/env python3
"""008-4 T307 通用落库（S2＋S3）：config JSON 驱动，两段事务，动态取号。

config: {"ref_id":null,"file_rel":"...","title":"...","author":"MCGREW T","year":"2013","publisher":"...",
 "isbn_doi":"...","bib":"...","url":"...","source_type":"academic_work","layer":5,"tier_basis":"...",
 "reliability":"...","quote":"...","fact_text":"...","claim_text":"...","claim_type":"INTERPRETATION",
 "batch":"t307-g4-b051"}
ref_id 为 null 时取 references 数值 max+1。
"""
import hashlib
import json
import sys
from datetime import datetime

import duckdb

ROOT = r"D:\librebsd"
REF_DB = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
NOW = datetime.now().isoformat(timespec="seconds")


def main(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    file_path = ROOT + "\\" + cfg["file_rel"].replace("/", "\\")
    data = open(file_path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    text = data.decode("utf-8")
    n = len(data)
    paras = [p.strip() for p in text.split("\n\n")]
    blocks = [p for p in paras if p and not p.startswith("#")]

    con = duckdb.connect(REF_DB)
    con.execute("BEGIN")
    ref_id = cfg.get("ref_id")
    if not ref_id:
        mx = con.execute("SELECT max(try_cast(id AS BIGINT)) FROM reference").fetchone()[0]
        ref_id = str(mx + 1)
    assert con.execute("SELECT count(*) FROM reference WHERE id=?", [ref_id]).fetchone()[0] == 0, "ref 已存在"
    con.execute("INSERT INTO reference (id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,created_at,updated_at,"
                "source_tier,doi,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [ref_id, cfg["file_rel"], cfg["file_rel"].rsplit("/", 1)[-1], "md", cfg["title"], cfg["author"],
                 cfg["year"], cfg["publisher"], cfg["isbn_doi"], "en", n, sha, cfg["bib"], cfg["url"],
                 "2026-12-08", "text", "kaoju_new", NOW, NOW, "secondary_authoritative", cfg["isbn_doi"], "done"])
    con.execute("INSERT INTO fulltext (id,reference_id,content,char_count,extraction_method,extracted_at,"
                "extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?)",
                [ref_id, ref_id, text, len(text), "web_fetch_excerpt", NOW,
                 "所引段落的逐字摘录（web_fetch 取得）；非全文", "utf-8", "lf"])
    for bi, p in enumerate(blocks):
        con.execute("INSERT INTO fulltext_blocks (reference_id,block_index,block_index_raw,block_type,"
                    "block_level,block_content,char_offset_start) VALUES (?,?,?,?,?,?,?)",
                    [ref_id, str(bi), str(bi), "text", "0.0", p, text.find(p)])
    con.execute("COMMIT")
    con.close()
    print("S2 done ref", ref_id, "blocks", len(blocks))
    anchor_block = next(bi for bi, p in enumerate(blocks) if cfg["quote"] in p)

    con = duckdb.connect(CLAIM_DB)
    con.execute("BEGIN")
    src_id = f"SRC-ref:{ref_id}"
    assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src_id]).fetchone()[0] == 0
    con.execute("""INSERT INTO raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,title,
        source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,first_hand,contemporary,retrospective,
        provenance_url,acquired_at,acquisition_method,reliability_grade,reliability_rationale,banned_source,doubt_flag,
        legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [src_id, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "reference",
                 ref_id, sha, cfg["title"], cfg["source_type"], "web", cfg["layer"], cfg["tier_basis"],
                 cfg["year"], "year", cfg["author"], False, False, True, cfg["url"], "2026-12-08",
                 "web_supplement", "secondary_authoritative", cfg["reliability"], False, False, "active",
                 NOW, NOW, "db_fulltext", cfg["file_rel"], "content", hashlib.sha256(text.encode()).hexdigest(), 1])
    mx = con.execute("SELECT max(CAST(split_part(evidence_id,'-',3) AS BIGINT)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    ev_id = f"EV-SUP-{mx + 1:06d}"
    con.execute("""INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,
        event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [ev_id, src_id, "url:" + cfg["url"].split("//", 1)[1] + f"#block{anchor_block}", cfg["quote"], "en",
                 cfg["fact_text"], "quote", cfg["year"], "year", 0.9, "g4-main", "single", NOW, NOW, "linked"])
    mx = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim").fetchone()[0]
    cid = f"CL-RM-{mx + 1:06d}"
    con.execute("""INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,created_by,created_at,updated_at,evidence_link_status)
        VALUES (?,?,?,?,?,?,?,?,?)""",
                [cid, cfg["claim_text"], cfg["claim_type"], cfg.get("evidence_level","L2"), "supported", f"supplement:V75-{cfg['batch']}", NOW, NOW, "linked"])
    mx = con.execute("SELECT coalesce(max(id),0) FROM claim_evidence").fetchone()[0]
    con.execute("INSERT INTO claim_evidence (id,claim_id,evidence_id,role,strength,disposition,created_at) VALUES (?,?,?,?,?,?,?)",
                [mx + 1, cid, ev_id, "primary", "direct", "adopted", NOW])
    con.execute("COMMIT")
    con.close()
    print("S3 done claim", cid, "evidence", ev_id, "block", anchor_block)


if __name__ == "__main__":
    main(sys.argv[1])
