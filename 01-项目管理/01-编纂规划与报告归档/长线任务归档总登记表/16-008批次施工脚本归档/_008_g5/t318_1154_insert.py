# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b024：V68 11.5.4「退出后组织页的取回」。
ref 10191（summerofcode.withgoogle.com Past Programs 归档页）登记 claim：
其归档只列 2016—2025 各年度，2015 及更早不在该新站归档；OpenBSD 2015 组织页原 google-melange 链接已失效，
唯 Wayback 存档（ref 10125）可取回。动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b024-20261209"
SID = "SRC-ref:10191"
ANCHOR = "url:summerofcode.withgoogle.com/archive#past-programs-2016-2025"
QUOTE = "2016 Program 1032 projects were completed with 178 open source organizations."
CLAIM_TEXT = (
    "summerofcode.withgoogle.com 的 Past Programs 归档页只逐年列出 2016—2025 各届（如 2016 届记 1032 个项目、"
    "178 个组织；2025 届记 1261 个项目、185 个组织），2015 及更早年度不在该新站归档之内；加之 OpenBSD 基金会 2015 年"
    "在 google-melange.com 的原组织页链接已失效（重定向回 GSoC 首页），故 OpenBSD 2015 组织页在新站与原链均不可取，"
    "唯 2015 年 5 月 2 日的 Internet Archive（Wayback）快照（ref 10125）尚可取得，其「归档仍留组织页」的情形实为"
    "「仅 Wayback 存档保留」，非「官方现站保留」。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10191'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10191 fulltext 逐字子串"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
# 复用既有 raw_source 10191，无则建（动态判）
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0]:
    print("raw_source 已存在:", SID)
else:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,"
        "provenance_url,acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "references",
         "10191", "GSoC Past Programs (per-year completed projects / org counts)", "official_doc", "web",
         "summerofcode.withgoogle.com Past Programs 归档页，逐年列 2016—2025 各届，2015 及更早不在新站归档",
         "2025", "year", None, "Google Summer of Code", False, False, True,
         "https://summerofcode.withgoogle.com/archive", now, "web_supplement", False, now, now, "db_fulltext", THASH])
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
        "VALUES (?,?,?,?,'en',?,'quote','2016-01-01','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE,
         "新站 Past Programs 归档上界列至 2016，2015 及更早不在归档", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10191#0)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()