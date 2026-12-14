# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b026：V68 11.6.1「免责声明的发布语境」。
为 ref 11501（Capsicum 提案串）登记 claim：该帖末尾含「strictly personal...represent employers」免责声明句式，
是同作者散见的免责体例；而 2017-04-03 退出声明（ref 10126）原文止于「…volunteers necessary to participate.」，
不含该免责段。动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b026-20261209"
SID = "SRC-ref:11501"
ANCHOR = "url:marc.info/?l=openbsd-tech&m=139469899528847#disclaimer"
QUOTE = ("This message is strictly personal and the opinions expressed do not\n"
         "represent those of my employers, either past or present.")
CLAIM_TEXT = (
    "同一批 GSoC 参与者（Loganaden 等）在 openbsd-tech 的 Capsicum 提案帖（ref 11501）末尾带有标准免责声明："
    "「This message is strictly personal and the opinions expressed do not represent those of my employers, either "
    "past or present.」；而 2017-04-03 退出声明（ref 10126）原文止于「…in light of the effort of the volunteers "
    "necessary to participate.」，其后无免责声明段。可见免责声明并非统一嵌在每条 GSoC 相关帖之后，而是随帖子"
    "性质（个人拟议 vs 组织立场表态）有选择地附上——退出声明作为组织层面表态反而不附个人免责声明。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='11501'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 11501 fulltext 逐字子串"

# 退出声明（10126）不含免责，单独断言（只读校验）
rc2 = duckdb.connect(REFDB, read_only=True)
wd = rc2.execute("SELECT content FROM fulltext WHERE reference_id='10126'").fetchone()[0]
rc2.close()
assert "strictly personal" not in wd, "退出声明竟含免责段，与实测矛盾，停止"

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
         "11501", "openbsd-tech：2014 GSoC 提案串「Porting Capsicum to OpenBSD」（散见参与，无官方项目页坐实）",
         "mailing_list", "email",
         "openbsd-tech 2014-03-13 Capsicum 提案串，帖末附 standard personal-opinion disclaimer",
         "2014-03-13", "day", "Velvindron, Loganaden", None, True, True, False,
         "https://marc.info/?l=openbsd-tech&m=139469899528847&w=2", now, "web_supplement", False, now, now, "db_fulltext", THASH])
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
         "Capsicum 提案帖末附 standard personal-opinion disclaimer", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 11501#disclaimer)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()