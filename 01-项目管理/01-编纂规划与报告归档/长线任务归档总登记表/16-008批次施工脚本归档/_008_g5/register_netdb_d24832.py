# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 整改 b118：登记 D24832（libcasper cap_netdb，Ryan Moeller）为 ref＋claim（S3）。

来源：script/_008_g5/fetch/d24832_casernet.html（reviews.freebsd.org D24832，2026-12-13 抓取）。
用于 7.4.5 “工具改造 vs 服务扩展两条线、cap_netdb 非 GSoC” 的硬证据。
"""
import datetime
import hashlib
import html
import re

import duckdb
import time

REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b118-20261213"
TODAY = "2026-12-13"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
FILE = "script/_008_g5/fetch/d24832_casernet.html"
URL = "https://reviews.freebsd.org/D24832"
TITLE = "D24832: libcasper: Create a minimal cap_netdb service"
AUTHOR = "Ryan Moeller (rmoeller)"

# 清洗 HTML 取正文
h = open(FILE, encoding="utf-8", errors="ignore").read()
h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
t = re.sub(r"<[^>]+>", "\n", h)
t = html.unescape(t)
lines = [x.strip() for x in t.split("\n") if x.strip()]
CONTENT = "\n".join(lines)
CONTENT = re.sub(r"(?<=\S)\n(?=\S)", " ", CONTENT)

QUOTES = [
    "Create a casper service for netdb functions. Initially only cap_getprotobyname is implemented. I'm working on capsicumizing sockstat and needed this one.",
]
FACT = "D24832 由 Ryan Moeller 于 2020-05-13 提交，为 libcasper 建 cap_netdb 服务，服务于 sockstat 的 capsicum 化（社区工作，非 GSoC）"
for q in QUOTES:
    assert q in CONTENT, "quote 不在清洗全文: " + q[:50]

CLAIM = (
    "cap_netdb（libcasper 的 netdb 服务）由 Ryan Moeller（rmoeller）于 2020-05-13 提交评审 D24832，标题“libcasper: Create a minimal cap_netdb service”，"
    "summary 自述“I'm working on capsicumizing sockstat and needed this one.”——该服务是为 sockstat 的 capsicum 化所建，属社区工作线，"
    "作者非 2020 GSoC 学生、不由暑期项目资助，故与 2020 GSoC 的“基本系统工具改造”（Shubh Gupta）分属两条工作线。"
)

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
            sha = hashlib.sha256(CONTENT.encode("utf-8")).hexdigest()
            biblio = f"{AUTHOR}. {TITLE}[EB/OL]. 2020. {URL}."
            rc.execute(
                "INSERT INTO reference(id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                "page_count,file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,"
                "summary_md_path,created_at,updated_at,source_tier,year_raw,page_count_raw,file_size_raw,isbn,doi,extraction_status) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [rid, None, None, "review", TITLE, AUTHOR, 2020, "FreeBSD Project", None, "en",
                 None, len(CONTENT), sha, biblio, URL, TODAY, None, "ok",
                 None, NOW, NOW, "primary", "2020", None, None, None, None, "web_fetch_curl"])
            print("ref inserted:", rid)
        ftid = "FT-NULL-" + rid
        if not rc.execute("SELECT 1 FROM fulltext WHERE reference_id=?", [rid]).fetchone():
            rc.execute(
                "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [ftid, rid, CONTENT, str(len(CONTENT)), "native_text", NOW, "", "008-5 T318 整改 b118 D24832 入库", "UTF-8", "LF"])
            print("fulltext inserted:", ftid, len(CONTENT))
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
                [SID, "ref", REFS, "reference", rid, None, TITLE,
                 "code_review", "web", None, "FreeBSD Phabricator Differential D24832（作者自述与评审记录）",
                 "2020-05-13", "day", AUTHOR, None, "FreeBSD Project", None,
                 True, True, False, URL, None, None, TODAY + "T00:00:00", "web_fetch_curl",
                 None, None, False, False, "web_fetch", NOW, NOW, "db_fulltext", REFS, "content",
                 None, 1, "2020-05-13", "2020-05-13", "day", "2020-05-13"])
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
                    [eid, SID, "url:D24832#summary", q, "en", FACT, "quote",
                     "2020-05-13", "day", 0.95, BATCH, "checked", None, NOW, NOW, "linked"])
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
                [cid, CLAIM, "FACT", "2020-05-13", "2020-05-13", "day", "L3", "attribution_allowed", "supported",
                 None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
            chk = hc.execute("SELECT claim_text FROM claim WHERE claim_id=?", [cid]).fetchone()
            assert chk and chk[0] == CLAIM, "claim 抢号"
            print("  claim inserted:", cid)
        for eid in eids:
            if not hc.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, eid]).fetchone():
                nid = hc.execute("SELECT coalesce(max(id),0)+1 FROM claim_evidence").fetchone()[0]
                hc.execute("INSERT INTO claim_evidence(id,claim_id,evidence_id,role,strength,created_at) VALUES (?,?,?,?,?,?)",
                           [nid, cid, eid, "unspecified", None, NOW])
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