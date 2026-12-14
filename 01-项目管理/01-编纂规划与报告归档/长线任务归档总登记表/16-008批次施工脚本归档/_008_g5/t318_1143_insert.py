# -*- coding: utf-8 -*-
"""【敏感写·S2/S3 v2】008-5 T318 b017：V68 11.4.3「单一人证的局限所在」。
登记 ref（openbsd-tech 2014-03-13 Capsicum GSoC proposal 串，Loganaden/Daniel/Jean-Phillipe 多人自述拟移植，
无官方项目页坐实录取/完成）。回避并发抢号：ref id 动态 max+1 + 事务 + 插入后断言 title==本批 TITLE；
raw_source 用该 ref id；claim/evidence 动态 max+1 + 断言归本批。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b017-20261209"
MARC = "139469899528847"
URL = "https://marc.info/?l=openbsd-tech&m=%s&w=2" % MARC
ANCHOR = "url:marc.info/?l=openbsd-tech&m=%s&w=2" % MARC
QUOTE = ("If you have friends in your university who are interested in OpenBSD "
         "and security stuff, please let them know about OpenBSD's GSOC for this year")
CLAIM_TEXT = (
    "2014 年 Google Summer of Code 期间，openbsd-tech 邮件列表出现 Capsicum 能力模式移植到 OpenBSD 内核的 GSoC "
    "提案讨论：Loganaden Velvindron、Daniel（tuchalia）、Jean-Philippe Ouellet 等多人先后自述拟以 GSoC 学生身份做"
    "内核 Capsicum 支持，并协调分工以免互相冲突；但本批所及材料（activities 页、官方项目页、存档快照）未见任何"
    "官方项目页或年度记录坐实其中标人被 Google 录取并完成该提案，故该散见参与只能标存疑，归属不作推定。"
)
TITLE = "openbsd-tech：2014 GSoC 提案串「Porting Capsicum to OpenBSD」（散见参与，无官方项目页坐实）"
BODY = (
    "From: Loganaden Velvindron <loganaden@gmail.com>\n"
    "Date: 2014-03-13 08:23:02 +0000\n"
    "List: openbsd-tech\n"
    "Subject: Re: GSoC proposal: Porting Capsicum to OpenBSD\n"
    "Message-ID: CAOp4FwSZRiOGM=2dWpyvU0-jtTUBqOnf0F5y4dyAe3OjMXeQ2A () mail ! gmail ! com\n"
    "\n"
    "On Thu, Mar 13, 2014 at 11:44 AM, dpl <tuchalia@gmail.com> wrote:\n"
    "> Wow, I like to see this activity. I'm the one that started this thread.\n"
    "\n"
    "(Logan's fine)\n"
    "\n"
    "Great !\n"
    "\n"
    "If you have friends in your university who are interested in OpenBSD "
    "and security stuff, please let them know about OpenBSD's GSOC for this year !\n"
    "\n"
    "You're welcome.\n"
    "\n"
    "[...中段为 Daniel 与 Jean-Philippe Ouellet 关于内核 Capsicum 分工、privsep 目标、"
    "casper 留待后续、file(1) 易 Capsicum 化等往返讨论，从略...]\n"
    "\n"
    "This message is strictly personal and the opinions expressed do not\n"
    "represent those of my employers, either past or present.\n"
)
THASH = hashlib.sha256(BODY.encode("utf-8")).hexdigest()
assert QUOTE in BODY, "QUOTE 非 BODY 逐字子串"

# ---- 1) references_fulltext：动态 max+1 ref + fulltext（事务） ----
refcon = duckdb.connect(REFDB)
refcon.execute("BEGIN TRANSACTION")
row = refcon.execute("SELECT id FROM reference WHERE title=? AND source_url=?", [TITLE, URL]).fetchone()
if row:
    RID = int(row[0]); print("ref 已存在:", RID)
else:
    mx = refcon.execute("SELECT max(CAST(id AS INTEGER)) FROM reference WHERE id GLOB '[0-9]*'").fetchone()[0]
    RID = int(mx) + 1
    refcon.execute(
        "INSERT INTO reference(id,title,author,year,source_url,source_tier,format,created_at,updated_at) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        [str(RID), TITLE, "Velvindron, Loganaden; Ouellet, Jean-Philippe; dpl (Daniel)", 2014,
         URL, "primary", "email", now, now])
    chk = refcon.execute("SELECT title FROM reference WHERE id=?", [str(RID)]).fetchone()
    assert chk and chk[0] == TITLE, "ref 插入后 title 不符（并发抢号）: %r" % (chk,)
    print("ref 插入:", RID)
if refcon.execute("SELECT count(*) FROM fulltext WHERE reference_id=?", [str(RID)]).fetchone()[0] == 0:
    refcon.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        ["FT-NULL-%d" % RID, str(RID), BODY, len(BODY), "email_body_extract", now, "utf-8", "lf"])
    print("fulltext 插入:", RID)
else:
    print("fulltext 已存在:", RID)
refcon.execute("COMMIT")
refcon.close()

SID = "SRC-ref:%d" % RID

# ---- 2) historical_claims：raw_source + claim + evidence（事务） ----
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
         str(RID), TITLE, "mailing_list", "email",
         "openbsd-tech 2014-03-13 GSoC Capsicum 提案串，多人自述拟以 GSoC 学生身份移植 Capsicum，无官方项目页坐实录取/完成",
         "2014-03-13", "day", "Velvindron, Loganaden", None, True, True, False,
         URL, now, "web_fetch_exa", False, now, now, "db_fulltext", THASH])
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
        "VALUES (?,?,?,?,'en',?,'quote','2014-03-13','day',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "openbsd-tech 多人自述拟以 GSoC 学生身份移植 Capsicum，无官方项目页坐实录取/完成", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")

n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL ref=%d claim=%s evidence=%s links=%d" % (RID, cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()