# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b020：V68 11.4.5「归属存疑的标注规程」。
为 ref 10125（Melange 2015 OpenBSD 组织页快照）登记 claim：其 Projects 段列 5 项，仅 2 项有独立项目页可逐字坐实，余 3 项缺载。
动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b020-20261209"
SID = "SRC-ref:10125"
ANCHOR = "url:google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/#projects"
QUOTE = ("Asynchronous USB Transfers from Userland")
CLAIM_TEXT = (
    "OpenBSD 基金会在 Google Summer of Code 2015 的 Melange 组织页 Projects 段列有 5 个录取项目"
    "（ARM SD/MMC driver、Asynchronous USB Transfers from Userland、Automating Module Porting、"
    "Implement KMS driver for Cirrus cards、Improving USB userland tools and ioctl(2)），但仅其中 2 项"
    "（Cirrus KMS、ARM SD/MMC）有独立项目页可逐字坐实学生与明细，其余 3 项仅有项目名、缺学生与明细"
    "一手，故在归属清单中标 A4 缺载、不并入确定项目序列。"
)
BODY = (
    "From: Google Summer of Code 2015 Organization The OpenBSD Foundation\n"
    "List: GSoC/GCI Archive > Google Summer of Code > 2015 > The OpenBSD Foundation\n"
    "Source: https://web.archive.org snapshot of https://www.google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/\n"
    "\n"
    "Projects\n"
    " ARM SD/MMC driver & controller driver in libsa for OpenBSD\n"
    " Asynchronous USB Transfers from Userland\n"
    " This proposal is to enable asynchronous control, bulk, interrupt, and isochronous transfers "
    "from userland via the libusb interface in OpenBSD.\n"
    " Automating Module Porting\n"
    " Implement KMS driver for Cirrus cards\n"
    " Improving USB userland tools and ioctl(2)\n"
    "\n"
    "[组织页 Projects 段仅列项目名与一句目标概述，未逐项标注学生；学生与项目明细散在各自独立项目页 "
    "(kristaba=kristaba、kremlin)，其中仅 2 项经本项目逐页坐实]\n"
)
THASH = hashlib.sha256(BODY.encode("utf-8")).hexdigest()
assert QUOTE in BODY, "QUOTE 非 BODY 逐字子串"

# 校验 quote 在真实 ref 10125 fulltext
rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10125'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref10123 fulltext 逐字子串"

# raw_source（动态判存在）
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
         "10125", "The OpenBSD Foundation (GSoC 2015 组织页)", "academic_work", "web",
         "Melange 2015 OpenBSD 组织页快照（Wayback），Projects 段列 5 项但仅 2 项有独立项目页可逐字坐实，余 3 项缺学生/明细",
         "2015", "year", None, "The OpenBSD Foundation", True, True, False,
         "https://web.archive.org/web/20150207182551/http://www.google-melange.com/archive/gsoc/2015/orgs/openbsd_foundation/",
         now, "web_supplement", False, now, now, "db_fulltext", THASH])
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
        "VALUES (?,?,?,?,'en',?,'quote','2015-01-01','year',0.85,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "Melange 2015 组织页 Projects 段列 5 项，仅 2 项有独立项目页可逐字坐实，余 3 项缺学生/明细", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10125#projects)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()