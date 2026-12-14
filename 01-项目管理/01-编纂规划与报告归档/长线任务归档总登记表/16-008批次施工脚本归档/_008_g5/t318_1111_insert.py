# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b007：V68 11.1.1「基金会为参与主体」。
新源 Bob Beck 代表 OpenBSD Foundation 2014-02-25 公告（marc.info openbsd-misc），含免责声明。
登记 ref（动态 max+1）＋raw_source＋claim＋evidence。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b007-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
URL = "https://marc.info/?l=openbsd-misc&m=139328676904326&w=2"
TITLE = "openbsd-misc：Bob Beck 代表 OpenBSD Foundation 宣布参与 GSoC 2014（含免责声明）"
BIB = ("BECK B. Google Summer Of Code 2014[EB/OL]. openbsd-misc, 2014-02-25. " + URL + ".")
CONTENT = (
    "From: Bob Beck <beck () openbsdfoundation ! org>\n"
    "Date: 2014-02-25 0:02:57\n"
    "List: openbsd-misc\n"
    "Subject: Google Summer Of Code 2014.\n"
    "\n"
    "The OpenBSD Foundation is pleased to announce that we have been accepted as a mentoring organization for "
    "Google Summer of Code 2014. As such if you are a student who qualifies to apply for GSOC, you will be able "
    "to find us in Google's Summer of Code Application process. We have an ideas page which is located at "
    "http://www.openbsdfoundation.org/gsoc2014.html\n"
    "\n"
    "I will repeat my usual disclaimer here on behalf of the foundation - doing anything with GSOC does *not* "
    "guarantee the result will end up in OpenBSD or any related project. That having been said we hope to be able "
    "to put some mentors together with students to accomplish things that may become useful to the community at "
    "large.\n"
    "\n"
    "This will be our first year doing this, so we hope to learn from the experience and see if it will work out "
    "in future years.\n"
    "\n"
    "-Bob Beck - The OpenBSD Foundation."
)
CLAIM_TEXT = (
    "OpenBSD 参与编程之夏的主体是 OpenBSD 基金会这一法人实体，而非 OpenBSD 项目本身；基金会以自己的名义宣布"
    "“we have been accepted as a mentoring organization”，并附免责声明——doing anything with GSOC does *not* "
    "guarantee the result will end up in OpenBSD or any related project（做 GSoC 不保证成果会进入 OpenBSD 或相关项目），"
    "明示了“基金会参与”与“项目采纳”之间的界限。"
)
QUOTE = ("I will repeat my usual disclaimer here on behalf of the foundation - doing anything with GSOC does *not* "
         "guarantee the result will end up in OpenBSD or any related project.")
ANCHOR = "url:marc.info/?l=openbsd-misc&m=139328676904326"

refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Beck, Bob", 2014, URL, "primary", "email", "ok", BIB, "2014", now, now, "web_fetch_exa"])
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
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "email",
         "OpenBSD 基金会 Bob Beck 2014-02-25 公告，基金会官方一手，含免责声明", "2014-02-25", "day",
         "Beck, Bob", "The OpenBSD Foundation", True, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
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
        "VALUES (?,?,'FACT','day','L4','attribution_allowed','supported',?,?,?,?,'linked','known')",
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
        "VALUES (?,?,?,?,'en',?,'quote','2014-02-25','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "基金会公告附免责声明：做 GSoC 不保证成果进 OpenBSD", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()