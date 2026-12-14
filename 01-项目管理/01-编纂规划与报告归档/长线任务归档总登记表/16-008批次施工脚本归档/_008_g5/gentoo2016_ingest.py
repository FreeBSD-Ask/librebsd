"""008-5 T318 b041：Gentoo 2016 一手记述入库（ref＋fulltext＋claim＋evidence）。

来源：Nicolas Sebrecht《Our GSoC 2016 with Gentoo》(2016-04-23, offlineimap.org)。
动态取号＋事务＋title/quote 断言；幂等（按 source_url 查重）。
"""
import datetime
import hashlib
import os
import re
import shutil
import time

import duckdb

SRC_HTML = "script/_008_g5/gentoo2016.html"
SRC_TXT = "script/_008_g5/gentoo2016.txt"
SNAP_DIR = "04-现代研究文献/03-文献下载/07-网页参考"
SNAP_NAME = "20261210_nicolas_gsoc2016_gentoo.html"
URL = "https://www.offlineimap.org/gsoc2016/2016/04/23/GSoC2016-with-Gentoo.html"
TITLE = "Our GSoC 2016 with Gentoo"
AUTHOR = "Nicolas Sebrecht"
BATCH = "supp-V68-b041-20261210"
QUOTE = ("He decided to accept the projects by only considering those late results. "
         "Hence, none of the imapfw projects got accepted.")
CLAIM = ("2016 年 Gentoo 的编程之夏遴选出现一次翻盘：组织管理员在 4 月 20 日以一次迟来的主观投票"
         "（请各导师只列出五个偏好项目）为唯一定案依据，推翻此前按一分至五分制得到的技术排名，"
         "导致技术排名靠前的 imapfw 项目全部落选；事毕组织管理员以邮件回复维护己见，未设复核或申诉程序。")
FACT = "Gentoo 2016 年 GSoC 组织管理员以迟来主观投票为唯一依据定案，推翻前期技术评分，imapfw 项目全落选"
REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
TODAY = "2026-12-10"

text = open(SRC_TXT, encoding="utf-8").read()
assert QUOTE in text, "引文不在正文，先修 extraction"

os.makedirs(SNAP_DIR, exist_ok=True)
dst = os.path.join(SNAP_DIR, SNAP_NAME)
if not os.path.exists(dst):
    shutil.copyfile(SRC_HTML, dst)
raw = open(dst, "rb").read()
SHA = hashlib.sha256(raw).hexdigest()
SIZE = len(raw)
print("snapshot:", dst, SIZE, SHA[:16])

# ---------- refs DB ----------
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
            biblio = f"{AUTHOR}. {TITLE}[EB/OL]. {URL}.（访问日 {TODAY}）"
            rc.execute(
                "INSERT INTO reference(id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "page_count,file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,"
                "summary_md_path,created_at,updated_at,source_tier,year_raw,page_count_raw,file_size_raw,isbn,doi,extraction_status) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [RID, dst, SNAP_NAME, "html", TITLE, AUTHOR, 2016, "", "", "", None, SIZE, SHA, biblio, URL,
                 TODAY, "", "active", "", NOW, NOW, "primary", "2016", "", str(SIZE), None, None, "extracted"])
            chk = rc.execute("SELECT title FROM reference WHERE id=?", [RID]).fetchone()
            assert chk and chk[0] == TITLE, "ref 插入后 title 不符（并发抢号）"
            print("ref inserted:", RID)
        ftrow = rc.execute("SELECT id FROM fulltext WHERE reference_id=?", [RID]).fetchone()
        if not ftrow:
            fid = "FT-NULL-" + RID
            rc.execute(
                "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [fid, RID, text, str(len(text)), "native_text", NOW, "",
                 "008-5 T318 b041 Gentoo 2016 一手记述入库", "UTF-8", "LF"])
            print("fulltext inserted:", fid, len(text))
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

# ---------- claims DB ----------
SID = "SRC-ref:" + RID
for attempt in range(6):
    try:
        h = duckdb.connect(HC)
        h.execute("BEGIN TRANSACTION")
        if not h.execute("SELECT 1 FROM raw_source WHERE source_id=?", [SID]).fetchone():
            h.execute(
                "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,content_hash,title,"
                "source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,author_entity,"
                "organization,org_entity,first_hand,contemporary,retrospective,provenance_url,provenance_commit,"
                "provenance_archive,acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,local_path,text_column,"
                "text_hash,revision,date_start,date_end,date_certainty,date_display) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [SID, "ref", REFS, "references", RID, SHA, TITLE,
                 "academic_work", "web", 5,
                 "当事人（子组织导师）一手自述，单一视角；对组织管理员动机的推断属其个人判断",
                 "2016-04-23", "day", AUTHOR, None, "OfflineIMAP community", None,
                 True, True, False, URL, None, None, TODAY, "web_supplement",
                 "B", "当事人自述，事实过程可信，对他人动机与意图的推断须降级", False, False,
                 "web_supplement", NOW, NOW, "db_fulltext", REFS, "content",
                 hashlib.sha256(text.encode("utf-8")).hexdigest(), 1,
                 "2016-04-23", "2016-04-23", "day", "2016-04-23"])
        mxe = h.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
        EID = "EV-SUP-%06d" % (mxe + 1)
        if not h.execute("SELECT 1 FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone():
            h.execute(
                "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [EID, SID, "url:offlineimap.org/gsoc2016/2016/04/23/GSoC2016-with-Gentoo.html#accepted-projects",
                 QUOTE, "en", FACT, "quote", "2016-04-20", "day", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
            print("evidence inserted:", EID)
        else:
            EID = h.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, QUOTE]).fetchone()[0]
            print("evidence exists:", EID)
        mx = h.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
        CID = "CL-RM-%d" % (mx + 1)
        if not h.execute("SELECT 1 FROM claim WHERE claim_text=?", [CLAIM]).fetchone():
            h.execute(
                "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [CID, CLAIM, "FACT", "2016-04-20", "2016-04-20", "day", "L4", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
            chk = h.execute("SELECT claim_text FROM claim WHERE claim_id=?", [CID]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 插入后文本不符（并发抢号）"
            print("claim inserted:", CID)
        else:
            CID = h.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()[0]
            print("claim exists:", CID)
        if not h.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [CID, EID]).fetchone():
            h.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at) "
                      "VALUES (?,?,?,?,?,?,?)", [CID, EID, "unspecified", None, None, None, NOW])
        h.execute("COMMIT")
        h.close()
        print("RESULT", RID, EID, CID)
        break
    except Exception as e:
        print("claims retry", repr(e)[:100])
        try:
            h.close()
        except Exception:
            pass
        time.sleep(2)