# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b006：V68 11.2.5「首年项目清单的收录范围」。
源 ref 11485（GSoC 官方 2014 学生公告，opensource.googleblog.com，新登记）；claim 论 2014 首年项目级明细不全。
另引 Melange 2014 归档页可读的 2 个 OpenBSD 项目（kremlin/jpouellet）作部分明细。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b006-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
TITLE = "Google Open Source Blog：Students Announced for Google Summer of Code 2014"
URL = "https://opensource.googleblog.com/2014/04/students-announced-for-google-summer-of.html"
BIB = ("GOOGLE OPEN SOURCE BLOG. Students Announced for Google Summer of Code 2014[EB/OL]. 2014-04-21. "
       "https://opensource.googleblog.com/2014/04/students-announced-for-google-summer-of.html.")
CONTENT = (
    "Students Announced for Google Summer of Code 2014\n"
    "Monday, April 21, 2014\n"
    "\n"
    "Congratulations to the 1,307 students accepted for our 2014 Google Summer of Code! It was very tough "
    "for the 190 mentoring organizations to choose from the huge number of applications we received - 6,313 "
    "proposals from 4,420 students - and we want to thank everyone who applied."
)
CLAIM_TEXT = (
    "2014 年编程之夏受理方（Google）只公布全局统计——1 307 名学生获录取、190 个指导组织、6 313 份提案，"
    "未按组织逐项公布各组织录取学生名单；故 OpenBSD 2014 首年（基金会自述 5 名学生）的项目级明细，"
    "在受理方一侧仅能据 Melange 归档逐项目页部分取回（本批可读 Systemd utility replacements、Capsicum 两页），"
    "首年 5 项的完整名册仍未获一手确证，属缺载。"
)
QUOTE = ("Congratulations to the 1,307 students accepted for our 2014 Google Summer of Code! It was very tough "
         "for the 190 mentoring organizations to choose from the huge number of applications we received - 6,313 "
         "proposals from 4,420 students - and we want to thank everyone who applied.")
ANCHOR = "url:opensource.googleblog.com/2014/04/students-announced-for-google-summer-of.html"

# 1) 源登记（ref 11485）
refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Google Open Source Blog", 2014, URL, "primary", "web", "ok",
         BIB, "2014", now, now, "web_fetch_exa"])
    print("reference 插入完成")
else:
    print("reference 已存在")
if refcon.execute("SELECT count(*) FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0] == 0:
    refcon.execute("INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at) "
                   "VALUES (?,?,?,?,?,?)",
                   ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_exa", now])
    print("fulltext 插入完成")
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"
TH = hashlib.sha256(content.encode("utf-8")).hexdigest()

# 2) raw_source + claim + evidence
con = duckdb.connect(DB)
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "web",
         "Google 官方博客，2014-04-21 受理方公告，同时代官方一手", "2014-04-21", "day",
         "Google Open Source Blog", True, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
    print("raw_source 插入完成")
else:
    print("raw_source 已存在")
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
        "VALUES (?,?,'FACT','year','L4','attribution_allowed','supported',?,?,?,?,'linked','unknown')",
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
        "VALUES (?,?,?,?,'en',?,'quote','2014-04-21','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "2014 GSoC 受理方仅公布全局统计（1307 学生/190 组织/6313 提案），未逐组织列名", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()