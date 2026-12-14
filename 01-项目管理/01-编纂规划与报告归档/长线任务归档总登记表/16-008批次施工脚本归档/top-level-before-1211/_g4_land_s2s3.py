#!/usr/bin/env python3
"""008-4 T307 落库 S2+S3（两段事务）：先 REF_DB（references/fulltext/blocks），后 hc（raw_source/evidence/claim/claim_evidence）。

DuckDB 单事务只能写一个库，故拆二。任一段失败：REF 段可 DELETE 11482 重来；hc 段事务回滚。
"""
import hashlib
from datetime import datetime

import duckdb

ROOT = r"D:\librebsd"
REF_DB = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
CLAIM_DB = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
FILE_REL = "04-现代研究文献/03-文献下载/07-网页参考/2013_mcgrew_argument_from_silence_webref.md"
REF_ID = "11482"
EV_ID = "EV-SUP-005562"
SRC_ID = "SRC-ref:11482"
BATCH = "t307-g4-b050"
NOW = datetime.now().isoformat(timespec="seconds")

file_path = ROOT + "\\" + FILE_REL.replace("/", "\\")
data = open(file_path, "rb").read()
sha = hashlib.sha256(data).hexdigest()
text = data.decode("utf-8")
n = len(data)

BIB = "MCGREW T. The argument from silence[J]. Acta Analytica, 2013. DOI: 10.1007/s12136-013-0205-5."
URL = "https://timothymcgrew.com/wp-content/uploads/2024/01/The-Argument-from-Silence-Acta-Analytica-Tim-2013.pdf"

paras = [p.strip() for p in text.split("\n\n")]
blocks = [p for p in paras if p and not p.startswith("#")]

QUOTE = (
    "(R1) If the disputed event had actually transpired, then the author whose silence is being invoked "
    "could not have been ignorant of it.\n(R2) If the author had not been ignorant of the event, he could "
    "not have failed to mention it."
)
assert QUOTE in text, "quote 非逐字"

CLAIM_TEXT = ("从沉默出发的论证须以三项条件为前提：事件若发生，作者不可能一无所知；作者若知情，不可能不提及；"
              "作者若提及，今日应能见到证据。任一不成立，沉默不足以推出否定。")


def ref_phase():
    con = duckdb.connect(REF_DB)
    con.execute("BEGIN")
    con.execute("INSERT INTO reference (id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,created_at,updated_at,"
                "source_tier,doi,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [REF_ID, FILE_REL, FILE_REL.rsplit("/", 1)[-1], "md", "The Argument from Silence", "MCGREW T",
                 "2013", "Acta Analytica", "10.1007/s12136-013-0205-5", "en", n, sha, BIB, URL, "2026-12-08",
                 "text", "kaoju_new", NOW, NOW, "secondary_authoritative", "10.1007/s12136-013-0205-5", "done"])
    con.execute("INSERT INTO fulltext (id,reference_id,content,char_count,extraction_method,extracted_at,"
                "extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?)",
                [REF_ID, REF_ID, text, len(text), "web_fetch_excerpt", NOW,
                 "所引段落的逐字摘录（web_fetch 取得）；非全文", "utf-8", "lf"])
    for bi, p in enumerate(blocks):
        con.execute("INSERT INTO fulltext_blocks (reference_id,block_index,block_index_raw,block_type,"
                    "block_level,block_content,char_offset_start) VALUES (?,?,?,?,?,?,?)",
                    [REF_ID, str(bi), str(bi), "text", "0.0", p, text.find(p)])
    con.execute("COMMIT")
    con.close()
    print("S2 done: ref", REF_ID, "blocks", len(blocks))


def hc_phase():
    con = duckdb.connect(CLAIM_DB)
    con.execute("BEGIN")
    con.execute("""INSERT INTO raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,title,
        source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,first_hand,contemporary,retrospective,
        provenance_url,acquired_at,acquisition_method,reliability_grade,reliability_rationale,banned_source,doubt_flag,
        legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [SRC_ID, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "reference", REF_ID,
                 sha, "The Argument from Silence", "academic_work", "web", 5, "peer-reviewed philosophy journal",
                 "2013", "year", "MCGREW T", False, False, True, URL, "2026-12-08", "web_supplement",
                 "secondary_authoritative", "同行评议期刊论文", False, False, "active", NOW, NOW, "db_fulltext",
                 FILE_REL, "content", hashlib.sha256(text.encode()).hexdigest(), 1])
    maxev = con.execute("SELECT max(CAST(split_part(evidence_id,'-',3) AS BIGINT)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    ev_id = f"EV-SUP-{maxev + 1:06d}"
    con.execute("""INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,
        event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [ev_id, SRC_ID, "url:" + URL.split("//", 1)[1] + "#R1-R2", QUOTE, "en",
                 "沉默论证的最低门槛是三项条件（R1-R3）同时成立", "quote", "2013", "year", 0.9,
                 "g4-main", "single", NOW, NOW, "linked"])
    maxc = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim").fetchone()[0]
    cid = f"CL-RM-{maxc + 1:06d}"
    con.execute("""INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,created_by,created_at,updated_at,evidence_link_status)
        VALUES (?,?,?,?,?,?,?,?,?)""", [cid, CLAIM_TEXT, "INTERPRETATION", "L2", "supported", f"supplement:V75-{BATCH}", NOW, NOW, "linked"])
    maxce = con.execute("SELECT coalesce(max(id),0) FROM claim_evidence").fetchone()[0]
    con.execute("INSERT INTO claim_evidence (id,claim_id,evidence_id,role,strength,disposition,created_at) VALUES (?,?,?,?,?,?,?)",
                [maxce + 1, cid, ev_id, "primary", "direct", "adopted", NOW])
    con.execute("COMMIT")
    con.close()
    print("S3 done: claim", cid, "evidence", ev_id)


if __name__ == "__main__":
    ref_phase()
    hc_phase()
