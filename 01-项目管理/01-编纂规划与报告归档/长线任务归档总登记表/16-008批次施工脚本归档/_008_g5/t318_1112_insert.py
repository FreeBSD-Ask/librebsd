# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b008：V68 11.1.2「组织名单的年份跨度」。
新源 Ken Westerback 代表 OpenBSD Foundation 2015-03-04 公告（marc.info openbsd-announce）。
登记 ref（动态 max+1）＋raw_source＋claim＋evidence。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b008-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
URL = "https://marc.info/?l=openbsd-announce&m=142548355421826&w=2"
TITLE = "openbsd-announce：Ken Westerback 代表 OpenBSD Foundation 宣布参与 GSoC 2015"
BIB = "WESTERBACK K. OpenBSD Foundation GSOC 2015[EB/OL]. openbsd-announce, 2015-03-04. " + URL + "."
CONTENT = (
    "From: Kenneth Westerback <kwesterback () gmail ! com>\n"
    "Date: 2015-03-04 14:32:34\n"
    "List: openbsd-announce\n"
    "Subject: OpenBSD Foundation GSOC 2015\n"
    "\n"
    "The OpenBSD Foundation is pleased to announce that we have been accepted as a mentoring organization for "
    "Google Summer of Code 2015. As such if you are a student who qualifies to apply for GSOC, you will be able "
    "to find us in Google's Summer of Code Application process.For details on the application process and the "
    "relevant timelines please see https://www.google-melange.com/gsoc/homepage/google/gsoc2015\n"
    "\n"
    "We have an ideas page which is located at http://www.openbsdfoundation.org/gsoc2015.html\n"
    "\n"
    "I will repeat my usual disclaimer here on behalf of the foundation - doing anything with GSOC does *not* "
    "guarantee the result will end up in OpenBSD or any related project. That having been said we hope to be able "
    "to put some mentors together with students to accomplish things that may become useful to the community at "
    "large.\n"
    "\n"
    ".... Ken Westerback, The OpenBSD Foundation ...."
)
CLAIM_TEXT = (
    "OpenBSD 基金会作为 GSoC 指导组织的官方记录见 2014 年（Bob Beck 公告）与 2015 年（Ken Westerback 公告）两届；"
    "2015 年公告同样以“The OpenBSD Foundation is pleased to announce that we have been accepted as a mentoring "
    "organization for Google Summer of Code 2015”名义发布、并重申同一 usual disclaimer，与 2014 年公告构成"
    "“两度参与、2014—2015 跨度”的一手证据。"
)
QUOTE = ("The OpenBSD Foundation is pleased to announce that we have been accepted as a mentoring organization "
         "for Google Summer of Code 2015.")
ANCHOR = "url:marc.info/?l=openbsd-announce&m=142548355421826"

refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Westerback, Ken", 2015, URL, "primary", "email", "ok", BIB, "2015", now, now, "web_fetch_exa"])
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
         "OpenBSD 基金会 Ken Westerback 2015-03-04 公告，基金会官方一手", "2015-03-04", "day",
         "Westerback, Ken", "The OpenBSD Foundation", True, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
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
        "VALUES (?,?,?,?,'en',?,'quote','2015-03-04','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "基金会 2015 年再度以指导组织身份参与 GSoC（两届之二）", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()