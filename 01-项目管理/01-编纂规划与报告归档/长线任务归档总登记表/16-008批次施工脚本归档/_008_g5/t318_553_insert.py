# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b094：V68 5.5.3「未通过样本的分工归属」。
新 claim：Jake Freeland 2022-04-08 追索 2008 rfrench_mpls Perforce 工作 + Warner Losh 2022-04-09 回复
（Perforce 已过期/无许可/个人副本无该项目/Wayback 不完整）。RAW_SOURCE 新建，ROW_MINE 型。
动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
MAILDB = "03-原始史料库/11-邮件列表史料/01-freebsd/freebsd_mail_core.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b094-20261212"

SID = "SRC-rowmine:freebsd-hackers.messages.947232"
Q1 = ("I am trying to dig up some work from a Google Summer of Code\r\nproject back in 2008. I contacted the developer "
      "and they provided\r\nthis link to retrieve it")
Q2 = ("perforce dropped FreeBSD support years ago and the old binaries have\r\neffectively expired, so the project no "
      "longer has a license.")
Q3 = "The data on the wayback machine isn't\r\ncomplete, so we can't scrape it from there"

mc = duckdb.connect(MAILDB, read_only=True)
b1 = mc.execute("SELECT body FROM messages WHERE id=947232").fetchone()[0]
b2 = mc.execute("SELECT body FROM messages WHERE id=947236").fetchone()[0]
mc.close()
for q, b in ((Q1, b1), (Q2, b2), (Q3, b2)):
    assert q in b, "quote 非邮件全文逐字子串: " + q[:50]

CLAIM_TEXT = (
    "2022-04-08，Jake Freeland 为在 2022 年编程之夏续做 2008 年 rfrench_mpls 项目，联系原开发者取得 Wayback "
    "链接（p4web.freebsd.org /depot/projects/soc2008/rfrench_mpls/），询问是否仍有人能访问该 Perforce 代码；"
    "次日 Warner Losh 回复：FreeBSD 早年有 Perforce 许可，但 Perforce 多年前即不支持 FreeBSD、旧二进制过期、项目"
    "已无许可；他本人收集的 perforce 树副本中没有该项目的部分数据，Wayback 数据不完整亦无法抓取。即项目归属可定"
    "（2008 soc2008/rfrench_mpls），内容不可得。"
)

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "rowmine", MAILDB, "messages", "947232", "Lost GSoC Work in Perforce Repo", "mailing_list", "email",
         "freebsd-hackers 邮件列表原帖，Jake Freeland 2022-04-08，当事人一手", "2022-04-08", "day",
         "Freeland, Jake", "FreeBSD Project", True, True, False,
         "https://web.archive.org/web/20180218121528/https://p4web.freebsd.org/@md=d&cd=//depot/projects/soc2008/&c=AN8@//depot/projects/soc2008/rfrench_mpls/?ac=83",
         now, "rowmine_revisit", False, now, now, "db_fulltext", hashlib.sha256(b1.encode("utf-8")).hexdigest()])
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
    ("fhk_947232", Q1, "2022-04-08", "原帖：为续做 2008 项目联系原开发者取得 Wayback 链接"),
    ("fhk_947236_p4", Q2, "2022-04-09", "Losh：Perforce 不支持 FreeBSD、旧二进制过期、项目无许可"),
    ("fhk_947236_wb", Q3, "2022-04-09", "Losh：Wayback 数据不完整不可抓取，个人 perforce 副本亦无该项目数据"),
]
evids = []
for anchor, quote, edate, fact in EVS:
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
        "VALUES (?,?,?,?,'en',?,'quote',?,'day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, edate, BY, now, now])
    evids.append(evid)
    print("evidence 插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)",
                    [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s evidences=%d links=%d" % (cid, len(evids), n3))
assert n1 == 1 and n3 == len(evids)
con.close()