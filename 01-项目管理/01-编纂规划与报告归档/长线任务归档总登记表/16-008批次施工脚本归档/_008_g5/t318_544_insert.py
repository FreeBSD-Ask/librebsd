# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b092：V68 5.4.4「转化人数的量值待核」。
新源：Murray Stokely 2008-02-29 博客（freebsd.stokely.org，含 8 人名单与 3-17 评论“至少 9 人”，
并给出 2005—2007 三年 58 名学生的分母）。登记 ref/fulltext/block/raw_source/claim/3 evidence。
动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b092-20261211"

CONTENT = open("script/_008_g5/stokely_blog_clean.txt", encoding="utf-8").read()

Q58 = ("it got me wondering about the 58 students that participated in FreeBSD Projects for Summer of Code in "
       "2005, 2006, and 2007")
Q8 = ("And finally, the following 8 students (I hope I didn't forget any?) were given full commit access to the "
      "FreeBSD source code repository to facilitate their continuing development work on FreeBSD after the Summer "
      "of Code ended :")
Q9 = ("Roman Divacky has just become a full fledged src/ committer after spending two summers working on Linux 2.6 "
      "compatibility. That brings the count to at least 9 former Summer of Code students that are now committers.")
for q in (Q58, Q8, Q9):
    assert q in CONTENT, "quote 非清洗全文逐字子串: " + q[:50]

TITLE = "Murray's FreeBSD Notes: Where are they now? (Summer of Code Alumni)"
URL = "http://freebsd.stokely.org/2008/02/where-are-they-now-freebsd-summer-of.html"
BIB = ("STOKELY M. Where are they now? (Summer of Code Alumni)[EB/OL]. Murray's FreeBSD Notes, 2008-02-29"
       "[2026-12-11]. " + URL + ".")

CLAIM_TEXT = (
    "FreeBSD 核心团队成员、GSoC 组织者 Murray Stokely 2008-02-29 博客回顾 2005—2007 三届编程之夏 58 名学员去向，"
    "列出 8 名获完整源码提交权限者名单（Michael Bushkov、Ulf Lilleengen、Kai Wang、Rui Paulo、Attilio Rao、"
    "Gábor Kövesdán、Paolo Pisati、Shteryana Shopova）；3 月 17 日评论补充 Roman Divacky 亦刚成为 src/ 提交者，"
    "称「至少 9 名」前学员现为 committer。即 9 人＝8 人名单＋Roman Divacky，分母为三年 58 名学员。"
)

rc = duckdb.connect(REFDB)
RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
if rc.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Stokely, Murray", 2008, URL, "primary", "blog", "ok", BIB, "2008", now, now, "web_fetch_tavily"])
    rid_ft = "FT-NULL-" + RID
    rc.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        [rid_ft, RID, CONTENT, len(CONTENT), "web_fetch_tavily", now, "UTF-8", "LF"])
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
        [SID, "ref", REFDB, "references", RID, TITLE, "web_archive", "blog",
         "FreeBSD 核心团队成员 Murray Stokely 个人博客，2008-02-29，当事人一手回顾", "2008-02-29", "day",
         "Stokely, Murray", "FreeBSD Project", True, True, False, URL, now, "web_fetch_tavily", False, now, now,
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
        "VALUES (?,?,'FACT','day','L4','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim 插入:", cid)

EVS = [
    ("url:" + URL + "#post-58", Q58, "2008-02-29", "day", "三年（2005—2007）共 58 名学生参与 FreeBSD 项目，给量值以分母"),
    ("url:" + URL + "#post-8", Q8, "2008-02-29", "day", "正文列 8 名获完整提交权限者名单"),
    ("url:" + URL + "#comment-3127078068888580919", Q9, "2008-03-17", "day", "3-17 评论：Roman Divacky 亦成 src/ 提交者，至少 9 人"),
]
evids = []
for anchor, quote, edate, eprec, fact in EVS:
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
        "VALUES (?,?,?,?,'en',?,'quote',?,?,0.9,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, edate, eprec, BY, now, now])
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