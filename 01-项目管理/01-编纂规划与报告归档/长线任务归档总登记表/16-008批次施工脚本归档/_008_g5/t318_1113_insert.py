# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b009：V68 11.1.3「家族序与时间序的取舍」。
新源 DragonFly 官方 GoogleSoC2008 页（primary）。登记 ref＋raw_source＋claim＋evidence。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b009-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
URL = "https://www.dragonflybsd.org/docs/developer/GoogleSoC2008/"
TITLE = "DragonFlyBSD 官方文档：Google Summer of Code 2008（7 个名额）"
BIB = "THE DRAGONFLY BSD PROJECT. GoogleSoC2008[EB/OL]. " + URL + "[2026-12-09]."
CONTENT = (
    "DragonFlyBSD: GoogleSoC2008\n"
    "Google Summer of Code 2008\n"
    "This page describes DragonFly's participation in Google's Summer of Code 2008.\n"
    "We have been given seven slots: Google GSoC - DragonFly BSD\n"
    "DragonFly Projects\n"
    "1. Enhance dma\n"
    "2. Port DragonFly to the AMD64 architecture\n"
    "3. RFC3542 support\n"
    "4. Proportional share userland scheduling algorithm\n"
    "5. Anticipatory disk I/O scheduler\n"
    "6. LiveCD with a DragonFly-specific X desktop\n"
    "\n"
    "DragonFly Projects\n"
    "\n"
    "Enhance dma - Max Lindner, mentored by Matthias Schmidt\n"
    "Port DragonFly to the AMD64 architecture - Jordan Gordeev, mentored by Matthew Dillon\n"
    "RFC3542 support - Dashu Huang, mentored by Hasso Tepper\n"
    "Proportional share userland scheduling algorithm - Mayur Narayan Bhosle, mentored by Jeffrey Hsu\n"
    "Anticipatory disk I/O scheduler - Nirmal Thacker, mentored by Simon Schubert\n"
    "LiveCD with a DragonFly-specific X desktop - Louisa Luciani, mentored by Sascha Wildner"
)
CLAIM_TEXT = (
    "DragonFly BSD 项目在 2008 年即已参加 Google Summer of Code（官方页记其“We have been given seven slots”，"
    "并列出六个项目与学生、导师名），其参与起点早于 OpenBSD 基金会的 2014 年首度参与；故本卷参与史诸章若按家族序"
    "（FreeBSD→NetBSD→OpenBSD→DragonFly）编排，OpenBSD 一章的 2014 起点会晚于其后 DragonFly 一章的 2008 起点，"
    "此即家族序优先于时间序的取舍所据的事实。"
)
QUOTE = "We have been given seven slots: Google GSoC - DragonFly BSD"
ANCHOR = "url:dragonflybsd.org/docs/developer/GoogleSoC2008"

refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "The DragonFly BSD Project", 2008, URL, "primary", "web", "ok", BIB, "2008", now, now, "web_fetch_exa"])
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
        "tier_basis,source_date,date_precision,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "web",
         "DragonFly 项目官方文档页，2008 年参与实录，项目方一手", "2008-01-01", "year",
         "The DragonFly BSD Project", True, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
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
        [evid, SID, ANCHOR, QUOTE, "DragonFly 2008 即参与 GSoC（七个名额），早于 OpenBSD 2014", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()