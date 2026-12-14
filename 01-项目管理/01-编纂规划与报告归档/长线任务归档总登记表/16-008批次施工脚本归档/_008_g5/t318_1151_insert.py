# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b021：V68 11.5.1「退出声明的发表日」。
ref 10126（marc.info 原帖 txt）登记 claim：2017-04-03 04:16:21 Bob Beck 于 openbsd-misc 发表退出声明。
动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b021-20261209"
SID = "SRC-ref:10126"
ANCHOR = "url:marc.info/?l=openbsd-misc&m=149119308705465#date"
QUOTE = "Date: Mon, 03 Apr 2017 04:16:21 +0000"
CLAIM_TEXT = (
    "OpenBSD 基金会 Bob Beck 关于退出 Google Summer of Code 的声明，于 2017 年 4 月 3 日 04:16:21（UTC）"
    "在 openbsd-misc 邮件列表发表，主题为「Re: Why isn't OpenBSD in Google Summer of Code 2017?...」，"
    "发件人为 Bob Beck <beck@obtuse.com>。此为退出声明的确切发表时点与渠道。"
)
BODY = (
    "From openbsd-misc Mon Apr 03 04:16:21 2017\n"
    "From: Bob Beck <beck () obtuse ! com>\n"
    "Date: Mon, 03 Apr 2017 04:16:21 +0000\n"
    "To: openbsd-misc\n"
    "Subject: Re: Why isn't OpenBSD in Google Summer of Code 2017?...\n"
    "Message-Id: <CAComcpPC7=HgO3zvBf0wdqrLjmDDYcvv=a9M39Y+V5pRYtfccA () mail ! gmail ! com>\n"
    "X-MARC-Message: https://marc.info/?l=openbsd-misc&m=149119308705465\n"
    "\n"
    "We tried it for two years, it was too much effort on the part of the\n"
    "foundation organizers mentors to deal with the bureaucracy involved, and we\n"
    "didn't really see enough\n"
    "return in terms of new developers to the project, which, frankly being\n"
    "selfish on OpenBSD's part is the only reason for us to do it.\n"
    "\n"
    "Both Ken Westerback and I organized our end of it and dealt with the google\n"
    "paperwork the two years we did it, Neither of us is willing to do it again,\n"
    "and while I won't\n"
    "directly speak for Ken, I would not support us spending effort on this when\n"
    "there are lots of other things to do.. It just doesn't have the benefit for\n"
    "OpenBSD, especially\n"
    "in light of the effort of the volunteers necessary to participate.\n"
)
THASH = hashlib.sha256(BODY.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10126'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10126 fulltext 逐字子串"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0]:
    print("raw_source 已存在:", SID)
else:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,"
        "provenance_url,acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "references",
         "10126", "Bob Beck: Re: Why isn't OpenBSD in GSoC 2017? (2017-04-03)", "academic_work", "email",
         "Bob Beck 2017-04-03 04:16:21 于 openbsd-misc 发帖原文（marc.info 存档 txt），退出声明的确切发表时点",
         "2017-04-03", "day", "Beck, Bob", "The OpenBSD Foundation", True, True, False,
         "http://marc.info/?l=openbsd-misc&m=149119308705465&w=2", now, "web_supplement", False, now, now, "db_fulltext", THASH])
    print("raw_source 插入:", SID)

if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0, "claim id 撞号"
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
        "VALUES (?,?,?,?,'en',?,'quote','2017-04-03','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "退出声明 Date 头：2017-04-03 04:16:21 UTC 于 openbsd-misc 发表", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10126#date)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()