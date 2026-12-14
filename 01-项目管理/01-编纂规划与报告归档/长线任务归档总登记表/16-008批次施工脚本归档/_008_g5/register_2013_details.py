"""008-5 T318 b118：登记 2013 两项目详情页（CapsicumFeatures／CapsicumVideoCodecs）为 ref＋claim（S3）。

来源：script/_008_g5/fetch/CapsicumFeatures.txt、CapsicumVideoCodecs.txt（wiki raw，2026-12-13 抓取）。
写入 references_fulltext.duckdb（reference/fulltext）＋ historical_claims.duckdb（raw_source/evidence/claim/claim_evidence）。
动态取号＋事务＋断言；幂等。
"""
import datetime
import duckdb
import time

REFS = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
HC = "04-现代研究文献/historical_claims.duckdb"
BATCH = "supp-V68-b118-20261213"
TODAY = "2026-12-13"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

PAGES = [
    {
        "file": "script/_008_g5/fetch/CapsicumFeatures.txt",
        "url": "https://wiki.freebsd.org/SummerOfCode2013/CapsicumFeatures",
        "title": "SummerOfCode2013/CapsicumFeatures (Write new features for Capsicum)",
        "author": "Mariusz Zaborski (student); Pawel Jakub Dawidek (mentor)",
        "quotes": [
            "During this project I will write new features for Capsicum and I will also port ''fetch'' services to use Capsicum. New features in Capsicum will be:",
            "two new capability rights (CAP_SEND_RIGHTS and CAP_RECV_RIGHTS) for control sending and receive descriptors by Unix domain sockets.",
            "Port rwhod(8) ||<bgcolor=\"#80ff80\">COMPLETED - COMMITED",
        ],
        "claim": (
            "Mariusz Zaborski 的 2013 GSoC 项目（SummerOfCode2013/CapsicumFeatures，导师 Pawel Jakub Dawidek）为 Capsicum 添加新特性："
            "两枚新能力权 CAP_SEND_RIGHTS、CAP_RECV_RIGHTS（控制经 Unix 域套接字发送/接收描述符），并为 Casper 守护进程实现 system.unix、system.udp 服务；"
            "并移植 fetch(1)。项目状态表记 rwhod(8) 已提交（COMPLETED - COMMITED），bsdgrep(1) 部分完成，fetch(1)/system.unix/system.udp 未完成——"
            "即 2013 年项目从“改应用”上探到“改框架特性（新能力权、Casper 服务）”。"
        ),
        "fact": "2013 GSoC CapsicumFeatures 项目加两枚能力权与 Casper 服务，并移植 fetch(1)；rwhod(8) 已提交、其余多未完成",
        "level": "L3",
    },
    {
        "file": "script/_008_g5/fetch/CapsicumVideoCodecs.txt",
        "url": "https://wiki.freebsd.org/SummerOfCode2013/CapsicumVideoCodecs",
        "title": "SummerOfCode2013/CapsicumVideoCodecs (Port data compression services and video codecs to Capsicum)",
        "author": "Daniel Peyrolon (student); Brooks Davis (mentor)",
        "quotes": [
            "During this project I will port the following to Capsicum:",
            "In the process some libcapsicum refinements will be done. This way I can make as easy a possible the process of porting applications to Capsicum.",
            "Look for all the files opened during the program execution, and limit them. Search for the earliest moment in the program execution where we can enter capability mode, and enter it.",
        ],
        "claim": (
            "Daniel Peyrolon 的 2013 GSoC 项目（SummerOfCode2013/CapsicumVideoCodecs，导师 Brooks Davis）把数据压缩（bzip2、xz、zip）与视频编解码（libavcodec）移植进 Capsicum，"
            "并顺带改良 libcapsicum 以简化应用移植、撰写移植文档；方法为“枚举程序运行中打开的所有文件并加以限制、寻找可进入能力模式的最早时刻”。"
            "即 2013 年另一项目把“一整类服务（数据压缩、视频编解码）成面地搬进 Capsicum”，并以库改良降低移植成本。"
        ),
        "fact": "2013 GSoC CapsicumVideoCodecs 项目把 bzip2/xz/zip/libavcodec 移植进 Capsicum，改良 libcapsicum，方法为枚举打开文件并限制、尽早进能力模式",
        "level": "L3",
    },
]


def snap_body(path):
    raw = open(path, encoding="utf-8").read()
    return raw


# ---- 1) reference + fulltext (references_fulltext.duckdb) ----
for attempt in range(6):
    try:
        rc = duckdb.connect(REFS)
        rc.execute("BEGIN TRANSACTION")
        for p in PAGES:
            body = snap_body(p["file"])
            row = rc.execute("SELECT id FROM reference WHERE source_url=?", [p["url"]]).fetchone()
            if row:
                rid = str(row[0])
                print("ref exists:", rid, p["title"][:30])
            else:
                mx = rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone()[0]
                rid = str(mx + 1)
                import hashlib
                sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
                biblio = f"{p['author']}. {p['title']}[EB/OL]. 2013. {p['url']}."
                rc.execute(
                    "INSERT INTO reference(id,file_path,filename,format,title,author,year,publisher,isbn_doi,language,"
                    "page_count,file_size,sha256,bibliography_entry,source_url,download_date,ocr_status,status,"
                    "summary_md_path,created_at,updated_at,source_tier,year_raw,page_count_raw,file_size_raw,isbn,doi,extraction_status) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [rid, None, None, "project_page", p["title"], p["author"], 2013, None, None, "en",
                     None, len(body), sha, biblio, p["url"], TODAY, None, "ok",
                     None, NOW, NOW, "primary", "2013", None, None, None, None, "web_fetch_curl"])
                chk = rc.execute("SELECT title FROM reference WHERE id=?", [rid]).fetchone()
                assert chk and chk[0] == p["title"], "ref 抢号"
                print("ref inserted:", rid, p["title"][:30])
            ftid = "FT-NULL-" + rid
            if not rc.execute("SELECT 1 FROM fulltext WHERE reference_id=?", [rid]).fetchone():
                rc.execute(
                    "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,"
                    "page_markers,extraction_notes,encoding,line_ending) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ftid, rid, body, str(len(body)), "native_text", NOW, "",
                     "008-5 T318 b118 详情页入库", "UTF-8", "LF"])
                print("fulltext inserted:", ftid, len(body))
            p["_rid"] = rid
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

# ---- 2) raw_source + evidence + claim + claim_evidence ----
for p in PAGES:
    sid = "SRC-ref:" + p["_rid"]
    for attempt in range(6):
        try:
            hc = duckdb.connect(HC)
            hc.execute("BEGIN TRANSACTION")
            if not hc.execute("SELECT 1 FROM raw_source WHERE source_id=?", [sid]).fetchone():
                hc.execute(
                    "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,content_hash,title,"
                    "source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,author_entity,"
                    "organization,org_entity,first_hand,contemporary,retrospective,provenance_url,provenance_commit,"
                    "provenance_archive,acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                    "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,local_path,text_column,"
                    "text_hash,revision,date_start,date_end,date_certainty,date_display) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [sid, "ref", REFS, "references", p["_rid"], None, p["title"],
                     "official_doc", "web", None, "FreeBSD Wiki 2013 GSoC 项目详情页",
                     "2013-12-31", "year", p["author"], None, "The FreeBSD Project", None,
                     True, True, False, p["url"], None, None, TODAY + "T00:00:00", "web_fetch_curl",
                     None, None, False, False, "web_fetch", NOW, NOW, "db_fulltext", REFS, "content",
                     None, 1, "2013-01-01", "2013-12-31", "year", "2013"])
                print("raw_source inserted:", sid)
            # evidence
            for q in p["quotes"]:
                ex = hc.execute("SELECT evidence_id FROM evidence WHERE source_id=? AND quote=?", [sid, q]).fetchone()
                if not ex:
                    mxe = hc.execute("SELECT coalesce(max(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
                    eid = "EV-SUP-%06d" % (mxe + 1)
                    hc.execute(
                        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
                        "event_date,event_date_precision,confidence,extracted_by,extraction_review,legacy_refs,"
                        "created_at,updated_at,link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        [eid, sid, "url:" + p["url"].split("freebsd.org/")[-1] + "#body", q, "en", p["fact"], "quote",
                         "2013-12-31", "year", 0.9, BATCH, "checked", None, NOW, NOW, "linked"])
                    print("  evidence:", eid)
                else:
                    eid = ex[0]
                    print("  evidence exists:", eid)
                p.setdefault("_eids", []).append(eid)
            # claim
            cr = hc.execute("SELECT claim_id FROM claim WHERE claim_text=?", [p["claim"]]).fetchone()
            if cr:
                cid = cr[0]
                print("  claim exists:", cid)
            else:
                mx = hc.execute("SELECT coalesce(max(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
                cid = "CL-RM-%d" % (mx + 1)
                hc.execute(
                    "INSERT INTO claim(claim_id,claim_text,claim_type,time_start,time_end,time_precision,evidence_level,"
                    "wording_gate,status,parent_claim_id,impact_subtype,linked_arrow_id,controversy_id,created_by,"
                    "reviewed_by,created_at,updated_at,evidence_link_status,quality_note,date_start,date_end,"
                    "date_certainty,date_display,inference_method) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [cid, p["claim"], "FACT", "2013-01-01", "2013-12-31", "year", p["level"], "attribution_allowed", "supported",
                     None, None, None, None, BATCH, BATCH, NOW, NOW, "linked", None, None, None, "known", None, None])
                chk = hc.execute("SELECT claim_text FROM claim WHERE claim_id=?", [cid]).fetchone()
                assert chk and chk[0] == p["claim"], "claim 抢号"
                print("  claim inserted:", cid)
            p["_cid"] = cid
            for eid in p.get("_eids", []):
                if not hc.execute("SELECT 1 FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, eid]).fetchone():
                    hc.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,strength,disposition,search_log_ref,created_at) VALUES (?,?,?,?,?,?,?)",
                               [cid, eid, "unspecified", None, None, None, NOW])
            hc.execute("COMMIT")
            hc.close()
            print("RESULT", p["_rid"], p.get("_cid"))
            break
        except Exception as e:
            print("claims retry", repr(e)[:120])
            try:
                hc.close()
            except Exception:
                pass
            time.sleep(2)
