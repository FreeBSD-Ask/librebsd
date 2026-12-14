# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b105：订正 V68 5.5.5——2008 年申请数例外。
新 claim：Stokely 2008-04-22 freebsd-chat 邮件「funding 21 of our Summer of Code applicants (out of over 100
applications)」——2008 年申请数（100+）与资助数（21）。ROW_MINE 型，L4。
动态 id + 事务 + 逐字断言（含换行）+ 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
MAILDB = "03-原始史料库/11-邮件列表史料/01-freebsd/freebsd_mail_core.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b105-20261212"

SID = "SRC-rowmine:freebsd-chat.messages.893840"
QUOTE = ("Google announced today that they are funding 21 of our Summer of Code\napplicants (out of over 100 "
         "applications).")
CLAIM_TEXT = (
    "2008-04-22，Murray Stokely 在 freebsd-chat 宣布：Google 资助 21 名 FreeBSD 编程之夏申请者（“funding 21 of our "
    "Summer of Code applicants (out of over 100 applications)”），另有至少 10 份竞争力强的申请未获 Google 资助、被"
    "鼓励继续参与。此为 2008 年申请数（100 余份）与资助数（21）的当事人记载，与 2005 年“over 350 applications”并列，"
    "说明申请数并非只有个别年份可见。"
)

mc = duckdb.connect(MAILDB, read_only=True)
b = mc.execute("SELECT body FROM messages WHERE id=893840").fetchone()[0]
mc.close()
assert QUOTE in b, "quote 非原文逐字"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "rowmine", MAILDB, "messages", "893840", "Please welcome our Summer of Code Students", "mailing_list",
         "email", "freebsd-chat 邮件列表原帖，Stokely 2008-04-22，GSoC 组织者一手", "2008-04-22", "day",
         "Stokely, Murray", "FreeBSD Project", True, True, False, None, now, "rowmine_revisit", False, now, now,
         "db_fulltext", hashlib.sha256(b.encode("utf-8")).hexdigest()])
    print("raw_source 插入")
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
row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", ["fch_893840", QUOTE]).fetchone()
if row:
    evid = row[0]; print("evidence 已存在:", evid)
else:
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2008-04-22','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, "fch_893840", QUOTE, "2008 年 21 获资助／100 余申请；另 10 份未获资助被鼓励继续", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d" % (cid, evid, n3))
assert (n1, n3) == (1, 1)
con.close()