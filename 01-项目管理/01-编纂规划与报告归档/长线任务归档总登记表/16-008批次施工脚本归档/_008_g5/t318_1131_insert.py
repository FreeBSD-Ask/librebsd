# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b012：V68 11.3.1「五名学生的末次人数」。
新源 Google Melange 2015 OpenBSD 项目页 kremlin（Ian Sutton ARM SD/MMC，续 2014 systembsd）。
登记 ref＋raw_source＋claim＋evidence。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b012-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
URL = "https://www.google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/projects/kremlin.html"
TITLE = "Google Melange GSoC 2015：OpenBSD 项目 ARM SD/MMC driver & controller driver in libsa（Ian Sutton）"
BIB = "GOOGLE MELANGE. Google Summer of Code 2015 The OpenBSD Foundation Project ARM SD/MMC driver & controller driver in libsa for OpenBSD[EB/OL]. " + URL + "[2026-12-09]."
CONTENT = (
    "Google Summer of Code 2015 Organization The OpenBSD Foundation Project ARM SD/MMC driver & controller driver in libsa for OpenBSD\n"
    "GSoC/GCI Archive\n"
    "Google Summer of Code 2015 The OpenBSD Foundation\n"
    "ARM SD/MMC driver & controller driver in libsa for OpenBSD\n"
    "by Ian Sutton for The OpenBSD Foundation\n"
    "Most ARM \"System-on-a-chip\" devices lack solid firmware for interacting with SD cards which often constitute the "
    "main disk. OpenBSD needs a solid SD/MMC stack for interacting with such devices, implemented in its standalone "
    "library used at boot time. This would allow for the development of proper device-specific bootloaders, eventually "
    "a unified bootloader."
)
CLAIM_TEXT = (
    "Ian Sutton 在 2014 年 GSoC 做 systembsd 之后，2015 年再以 OpenBSD 基金会的项目“ARM SD/MMC driver & controller "
    "driver in libsa for OpenBSD”参与编程之夏，目标是在 libsa（启动用独立库）中实现 SD/MMC 栈以支持 ARM SoC 从 SD 卡启动；"
    "此即 2015 年（基金会末次参与）的具体项目之一，由 2014 年同一学生续作。"
)
QUOTE = ("Most ARM \"System-on-a-chip\" devices lack solid firmware for interacting with SD cards which often constitute "
         "the main disk. OpenBSD needs a solid SD/MMC stack for interacting with such devices, implemented in its "
         "standalone library used at boot time. This would allow for the development of proper device-specific "
         "bootloaders, eventually a unified bootloader.")
ANCHOR = "url:google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/projects/kremlin.html"

refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Sutton, Ian", 2015, URL, "primary", "web", "ok", BIB, "2015", now, now, "web_fetch_exa"])
    refcon.execute("INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at) "
                   "VALUES (?,?,?,?,?,?)", ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_exa", now])
    print("ref %s 登记完成" % RID)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"
TH = hashlib.sha256(content.encode("utf-8")).hexdigest()

con = duckdb.connect(DB)
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "web",
         "Google Melange 官方项目归档页，2015 年 OpenBSD 项目实录", "2015-01-01", "year",
         "Sutton, Ian", "The OpenBSD Foundation", False, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
    print("raw_source 插入完成")
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)
row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [ANCHOR, QUOTE]).fetchone()
if row:
    evid = row[0]; print("evidence 已存在:", evid)
else:
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "Ian Sutton 2015 续作 ARM SD/MMC（libsa）项目，2014 systembsd 学生跨届", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()