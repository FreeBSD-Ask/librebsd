"""008-5 T318 b124：登记 2020 项目详情页 CapsicumizationOfTheBaseSystem 为 ref＋claim（S3）。

来源：script/_008_g5/fetch/capsbase2020.txt（wiki raw，2026-12-13 抓取）。
"""
import datetime
import hashlib
import duckdb
import time

REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b124-20261213"
TODAY = "2026-12-13"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
FILE = "script/_008_g5/fetch/capsbase2020.txt"
URL = "https://wiki.freebsd.org/SummerOfCode2020Projects/CapsicumizationOfTheBaseSystem"
TITLE = "SummerOfCode2020Projects/CapsicumizationOfTheBaseSystem"
AUTHOR = "Shubh Gupta (student); Mariusz Zaborski, Mark Johnston (mentors)"
QUOTES = [
    "Writing an application which makes use of capsicum’s principles is not difficult. But what poses a challenge is to modify the existing applications. Most of the applications’ code was not written with privilege separation in mind.",
    "This project aims to sandbox some of them, namely traceroute6, fsck_ffs, fsdb, fsck_msdosfs, syslogd/file(1).",
    "The first phase involves getting to know the application, reading the code and understanding what the application does. This will help in identifying which part of the code is allowed in the capability mode and which is not.",
    "we select the most suitable point of calling cap_enter() and enter inside the sandbox. Now, our application runs inside a sandbox making use of Capsicum and Casper.",
]
CLAIM = (
    "Shubh Gupta 的 2020 GSoC 项目（SummerOfCode2020Projects/CapsicumizationOfTheBaseSystem，导师 Mariusz Zaborski、Mark Johnston）"
    "把基本系统应用 Capsicum 化，目标为 traceroute6、fsck_ffs、fsdb、fsck_msdosfs、syslogd/file(1)；项目称“写一个用 Capsicum 原则的新应用不难，难在改既有应用——多数应用代码未按权限分离设计”，"
    "方法分四阶段（读代码、重排代码/预先提供描述符、判断是否需要 Casper 服务、选择最合适的 cap_enter() 点）。"
    "Differential 表记 D25604（traceroute6）已接受，其余（fsck_msdosfs/fsdb/fsck_ffs/file）在评审中——即 2020 年把 2013 年的“应用层适配”推进到“基本系统工具成面沙箱化”。"
)
FACT = "2020 GSoC Capsicumization of the base system：目标 traceroute6/fsck_ffs/fsdb/fsck_msdosfs/syslogd/file，方法四阶段，D25604 已接受、余在评审"

raw = open(FILE, encoding="utf-8").read()
for q in QUOTES:
    assert q in raw, "quote 不在原文: " + q[:40]

# reference + fulltext
for attempt in range(6):
    try:
        rc = duckdb.connect(REFS)
        rc.execute("BEGIN TRANSACTION")
        row = rc.execute("SELECT id FROM reference WHERE source_url=?", [URL]).fetchone()
        if row:
            rid = str(row[0]); print("ref exists:", rid)
        else:
            mx = rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone()[0]
            rid = str(mx + 1)
            sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            biblio = f"{AUTHOR}. {TITLE}[EB/OL]. 2020. {URL}."
            rc.execute(
                "INSERT INTO reference(id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "page_count,file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,"
                "summary_md_path,created_at,updated_at,source_tier,year_raw,page_count_raw,file_size_raw,isbn,doi,extraction_status) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [rid, None, None, "project_page", TITLE, AUTHOR, 2020, None, None, "en",
                 None, len(raw), sha, biblio, URL, TODAY, None, "ok",
                 None, NOW, NOW, "primary", "2020", None, None, None, None, "web_fetch_curl"])
            print("ref inserted:", rid)
        ftid = "FT-NULL-" + rid
        if not rc.execute("SELECT 1 FROM fulltext WHERE reference_id=?", [rid]).fetchone():
            rc.execute(
                "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [ftid, rid, raw, str(len(raw)), "native_text", NOW, "", "008-5 T318 b124 详情页入库", "UTF-8", "LF"])
            print("fulltext inserted:", ftid, len(raw))
        rc.execute("COMMIT")
        rc.close()
        break
    except Exception as e:
        print("refs retry", repr(e)[:120])
        try:
            rc.close()
        except Exception:
            pass
        time.sleep(2)

# raw_source + evidence + claim
SID = "SRC-ref:" + rid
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
                [SID, "ref", REFS, "references", rid, None, TITLE,
                 "official_doc", "web", None, "FreeBSD Wiki 2020 GSoC 项目详情页",
                 "2020-12-31", "year", AUTHOR, None, "The FreeBSD Project", None,
                 True, True, False, URL, None, None, TODAY + "T00:00:00", "web_fetch_curl",
                 None, None, False, False, "web_fetch", NOW, NOW, "db_fulltext", REFS, "content",
                 None, 1, "2020-01-01", "2020-12-31", "year", "2020"])
            print("raw_source inserted:", SID)
        eids = []
        for q in QUOTES:
            ex = hc.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [SID, q]).fetchone()
            if ex:
                eids.append(ex[0]); print("  evidence exists:", ex[0])
            else:
                mxe = hc.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
                eid = "EV-SUP-%06d" % (mxe + 1)
                hc.execute(
                    "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                    "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                    "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [eid, SID, "url:SummerOfCode2020Projects/CapsicumizationOfTheBaseSystem#body", q, "en", FACT, "quote",
                     "2020-12-31", "year", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
                eids.append(eid); print("  evidence:", eid)
        cr = hc.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM]).fetchone()
        if cr:
            cid = cr[0]; print("  claim exists:", cid)
        else:
            mx = hc.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
            cid = "CL-RM-%d" % (mx + 1)
            hc.execute(
                "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [cid, CLAIM, "FACT", "2020-01-01", "2020-12-31", "year", "L3", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
            chk = hc.execute("SELECT claim_text FROM claim WHERE claim_id=?", [cid]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 抢号"
            print("  claim inserted:", cid)
        for eid in eids:
            if not hc.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, eid]).fetchone():
                hc.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at) VALUES (?,?,?,?,?,?,?)",
                           [cid, eid, "unspecified", None, None, None, NOW])
        hc.execute("COMMIT")
        hc.close()
        print("RESULT", rid, cid, len(eids), "evidence")
        break
    except Exception as e:
        print("claims retry", repr(e)[:120])
        try:
            hc.close()
        except Exception:
            pass
        time.sleep(2)
