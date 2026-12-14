# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b100：V68 5.7.1「非提交者任共同导师」＋5.7.2「外部仓库的正式接纳」。
新源：FreeBSD 2016Q3 状态报告（freebsd.org/status/report-2016-07-2016-09/，curl 抓取，清洗入库）。
登记 ref/fulltext/block/raw_source/claim/3 evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b100-20261212"

CONTENT = open("script/_008_g5/status_2016q3_clean.txt", encoding="utf-8").read()
TITLE = "FreeBSD Status Report - Third Quarter 2016"
URL = "https://www.freebsd.org/status/report-2016-07-2016-09/"
BIB = "The FreeBSD Project. FreeBSD Status Report - Third Quarter 2016[EB/OL]. 2016. " + URL + "."

Q1 = ("This year was rather unique in that we accepted for the first time well-known members of the community that are "
      "not src committers to co-mentor.")
Q2 = ("This year we are also had administrative issues with Perforce and have officially accepted the use of external "
      "repositories, in particular github, as requested by students.")
Q3 = "12 of 15 projects were successful, which we think is an excellent result for a Google Summer of Code."
for q in (Q1, Q2, Q3):
    assert q in CONTENT, "quote 非清洗全文逐字子串: " + q[:60]

CLAIM_TEXT = (
    "FreeBSD 2016 年第三季度状态报告的 GSoC 段记两处制度变更：其一，当年首次接受“well-known members of the community "
    "that are not src committers”担任共同导师（非 src 提交者任共同导师）；其二，因 Perforce 管理问题，正式接受以外部仓库"
    "（尤其 GitHub）托管学生工作，并接受上游非 FreeBSD 的项目。报告同时记 15 个项目中 12 个成功。"
)

rc = duckdb.connect(REFDB)
RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
if rc.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "The FreeBSD Project", 2016, URL, "primary", "status_report", "ok", BIB, "2016", now, now,
         "web_fetch_curl"])
    rc.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_curl", now, "UTF-8", "LF"])
    bid = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM fulltext_blocks").fetchone()[0] + 1)
    rc.execute(
        "INSERT INTO fulltext_blocks(id,reference_id,block_index,block_index_raw,block_type,block_level,"
        "block_content,block_page,block_context,char_offset_start,char_offset_end) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [bid, RID, "0", "0", "paragraph", "1", CONTENT, "", "", 0, len(CONTENT)])
    print("ref+fulltext+block 登记:", RID)
content = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
assert content == CONTENT
ref_sha = hashlib.sha256(CONTENT.encode("utf-8")).hexdigest()
rc.close()

SID = "SRC-ref:" + RID
con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "web",
         "FreeBSD 项目官方季度状态报告（2016Q3），项目自述一手", "2016-09-30", "day",
         "The FreeBSD Project", "FreeBSD Project", True, True, False, URL, now, "web_fetch_curl", False, now, now,
         "db_fulltext", ref_sha])
    print("raw_source 插入")
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute(
        "SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)

EVS = [
    ("url#co-mentor", Q1, "非 src 提交者首次任共同导师"),
    ("url#external-repos", Q2, "Perforce 问题促正式接受外部仓库（GitHub）"),
    ("url#12of15", Q3, "15 项目中 12 成功"),
]
evids = []
for anchor, quote, fact in EVS:
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append(row[0])
        print("evidence 已存在:", row[0])
        continue
    me = con.execute(
        "SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2016-09-30','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append(evid)
    print("evidence 插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
                    [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s evidences=%d links=%d ref=%s" % (cid, len(evids), n3, RID))
assert n1 == 1 and n3 == len(evids)
con.close()