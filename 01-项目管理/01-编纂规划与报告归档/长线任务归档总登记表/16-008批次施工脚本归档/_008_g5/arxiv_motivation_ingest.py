"""008-5 T318 b061：arXiv 1910.05798（Silva 等，GSoC 学生动机）入库＋claim。"""
import datetime
import hashlib
import os
import re
import shutil
import time

import duckdb

SRC_HTML = "script/_008_g5/arxiv1910.html"
SNAP_DIR = "04-现代研究文献/03-文献下载/07-网页参考"
SNAP_NAME = "20261210_arxiv_1910_05798_gsoc_student_motivations.html"
URL = "https://arxiv.org/abs/1910.05798"
TITLE = "Google Summer of Code: Student Motivations and Contributions"
AUTHOR = "Silva, Jefferson O.; Wiese, Igor; German, Daniel M.; Treude, Christoph; Gerosa, Marco A.; Steinmacher, Igor"
REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b061-20261210"
TODAY = "2026-12-10"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
QUOTE = ("Our results show that students enter GSoC for an enriching experience, not necessarily to become frequent contributors. "
         "Our data suggest that, while the stipends are an important motivator, the students participate for work experience and the ability "
         "to attach the name of the supporting organization to their resumés.")
CLAIM = ("Silva 等对 GSoC 2010—2015 学生与导师的调查（学生 141 份问卷、导师 53 份，另含访谈）显示：约 44% 学生认为把 GSoC 经历写进简历是参与的必需条件，"
         "摘要并称学生参与是为工作经历与“把支持组织的名字附在简历上的能力”；故资历与组织名是参与的主要动机之一。")
FACT = "调查（141 学生问卷）称 44% 视 GSoC 入简历为必需；摘要指学生为工作经历与组织名入简历而参与"

h = open(SRC_HTML, encoding="utf-8", errors="replace").read()
m = re.search(r'<blockquote class="abstract[^>]*>(.*?)</blockquote>', h, re.S)
assert m, "abstract 未取到"
ab = re.sub(r"(?s)<[^>]+>", "", m.group(1))
import html as HTML
ab = HTML.unescape(ab)
ab = " ".join(ab.split())
ab = ab.replace("Abstract:", "", 1).strip()
assert QUOTE in ab, "引文不在摘要"

os.makedirs(SNAP_DIR, exist_ok=True)
dst = os.path.join(SNAP_DIR, SNAP_NAME)
if not os.path.exists(dst):
    shutil.copyfile(SRC_HTML, dst)
raw = open(dst, "rb").read()
SHA = hashlib.sha256(raw).hexdigest()

for attempt in range(6):
    try:
        rc = duckdb.connect(REFS)
        rc.execute("BEGIN TRANSACTION")
        row = rc.execute("SELECT id FROM reference WHERE source_url=?", [URL]).fetchone()
        if row:
            RID = str(row[0])
            print("ref exists:", RID)
        else:
            mx = rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone()[0]
            RID = str(int(mx) + 1)
            biblio = f"{AUTHOR}. {TITLE}[EB/OL]. arXiv:1910.05798. (2019-10-13)[{TODAY}]. {URL}."
            rc.execute(
                "INSERT INTO reference(id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "page_count,file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,"
                "summary_md_path,created_at,updated_at,source_tier,year_raw,page_count_raw,file_size_raw,isbn,doi,extraction_status) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [RID, dst, SNAP_NAME, "html", TITLE, AUTHOR, 2020, "Journal of Systems and Software", "10.1016/j.jss.2019.110487",
                 "en", None, len(raw), SHA, biblio, URL, TODAY, "", "active", "", NOW, NOW, None, "2020", "",
                 str(len(raw)), None, "10.1016/j.jss.2019.110487", "extracted"])
            chk = rc.execute("SELECT title FROM reference WHERE id=?", [RID]).fetchone()
            assert chk and chk[0] == TITLE, "ref 抢号"
            print("ref inserted:", RID)
        if not rc.execute("SELECT 1 FROM fulltext WHERE reference_id=?", [RID]).fetchone():
            rc.execute("INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                       "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                       ["FT-NULL-" + RID, RID, ab, str(len(ab)), "native_text", NOW, "",
                        "008-5 T318 b061 摘要入库", "UTF-8", "LF"])
            print("fulltext inserted: FT-NULL-" + RID, len(ab))
        rc.execute("COMMIT")
        rc.close()
        break
    except Exception as e:
        print("refs retry", repr(e)[:100])
        try:
            rc.close()
        except Exception:
            pass
        time.sleep(2)

SID = "SRC-ref:" + RID
for attempt in range(6):
    try:
        hc = duckdb.connect(HC)
        hc.execute("BEGIN TRANSACTION")
        if not hc.execute("SELECT 1 FROM raw_source WHERE source_id=?", [SID]).fetchone():
            hc.execute(
                "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,content_hash,title,"
                "source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,author_entity,"
                "organization,org_entity,first_hand,contemporary,retrospective,provenance_url,provenance_commit,"
                "provenance_archive,acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,local_path,text_column,"
                "text_hash,revision,date_start,date_end,date_certainty,date_display) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [SID, "ref", REFS, "references", RID, SHA, TITLE,
                 "academic_work", "web", 5, "同行评议期刊论文（JSS 2020），作者含 Gerosa 等 OSS 研究者",
                 "2019-10-13", "day", AUTHOR, None, "Journal of Systems and Software", None,
                 False, False, True, URL, None, None, TODAY, "web_supplement",
                 "A", "同行评议论文，方法（问卷 141 份＋访谈）与局限自述完整", False, False,
                 "web_supplement", NOW, NOW, "db_fulltext", REFS, "content",
                 hashlib.sha256(ab.encode("utf-8")).hexdigest(), 1,
                 "2019-10-13", "2020-04-30", "year", "2019-10-13"])
        mxe = hc.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
        EID = "EV-SUP-%06d" % (mxe + 1)
        if not hc.execute("SELECT 1 FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone():
            hc.execute("INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                       "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                       "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       [EID, SID, "url:arxiv.org/abs/1910.05798#abstract", QUOTE, "en", FACT, "quote",
                        "2019-10-13", "day", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
            print("evidence inserted:", EID)
        else:
            EID = hc.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone()[0]
            print("evidence exists:", EID)
        cidrow = hc.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()
        if cidrow:
            CID = cidrow[0]
            print("claim exists:", CID)
        else:
            mx = hc.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
            CID = "CL-RM-%d" % (mx + 1)
            hc.execute(
                "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [CID, CLAIM, "FACT", "2019-01-01", "2019-12-31", "year", "L3", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
            chk = hc.execute("SELECT claim_text FROM claim WHERE claim_id=?", [CID]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 抢号"
            print("claim inserted:", CID)
        if not hc.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [CID, EID]).fetchone():
            hc.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at) VALUES (?,?,?,?,?,?,?)",
                       [CID, EID, "unspecified", None, None, None, NOW])
        hc.execute("COMMIT")
        hc.close()
        print("RESULT", RID, EID, CID)
        break
    except Exception as e:
        print("claims retry", repr(e)[:100])
        try:
            hc.close()
        except Exception:
            pass
        time.sleep(2)