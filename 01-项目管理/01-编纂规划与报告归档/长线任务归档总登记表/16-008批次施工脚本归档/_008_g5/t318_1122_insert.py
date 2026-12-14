# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b003：V68 11.2.2「systembsd 的垫片属性」。
源 ref 11484（openbsd-misc 邮件，Ian Sutton 本人同期自述，academic_work→学术记载，first_hand→L4）。
raw_source + claim + evidence + link。guard PASS 下直接写，动态取号，断言兜底。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b003-20261209"
SID = "SRC-ref:11484"
URL = "https://marc.info/?l=openbsd-misc&m=140419238511371&w=2"
TITLE = "OpenBSD misc 邮件列表：Ian Sutton 谈 systembsd（systemd 兼容 D-Bus 垫片）"
CONTENT_HASH = None  # 由 references_fulltext.fulltext 取
CLAIM_TEXT = (
    "systembsd 是 Ian Sutton 于 2014 年编程之夏为 OpenBSD 所作的 ports 层 D-Bus 垫片：它为 systemd 的 "
    "hostnamed、localed、timedated、logind 等接口各写一个与之 API 相似、映射到 OpenBSD 标准库的 D-Bus 守护进程，"
    "目的是移植依赖 systemd 接口的 GNOME 组件，而非替换 systemd 或进入 OpenBSD 基本系统；"
    "学生自述其代码须接受 ports 的常规审查，无 GSoC 学生特殊待遇。"
)
QUOTE = ("it is meant to provide a few very basic DBus interfaces who expose an API similar to systemd ones. "
         "this is necessary for porting some GNOME components that depend on them.")
ANCHOR = "url:marc.info/?l=openbsd-misc&m=140419238511371"

# 从 references_fulltext 取 content 算 text_hash
refcon = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=11484").fetchone()[0]
CONTENT_HASH = hashlib.sha256(content.encode("utf-8")).hexdigest()
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"

con = duckdb.connect(DB)
# raw_source（幂等）
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0]:
    print("raw_source 已存在")
else:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "references",
         "11484", TITLE, "academic_work", "email",
         "openbsd-misc 学生本人 2014-07-01 同期自述；systemd 兼容垫片 ports 属性，一手",
         "2014-01-01", "year", "Sutton, Ian", True, True, False, URL,
         now, "web_fetch_exa", False, now, now, "db_fulltext", CONTENT_HASH])
    print("raw_source 插入完成")

# claim（幂等按 claim_text）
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

# evidence（幂等按 anchor+quote）
row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [ANCHOR, QUOTE]).fetchone()
if row:
    evid = row[0]; print("evidence 已存在:", evid)
else:
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote',NULL,'year',0.95,?,'checked',?,?,'linked')",
        [evid, SID, ANCHOR, QUOTE, "systembsd 为 ports 层 D-Bus 垫片、移植 GNOME 而非替换 systemd", BY, now, now])
    print("evidence 插入:", evid)
# link（幂等）
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d text_hash=%s" % (cid, evid, n3, CONTENT_HASH[:12]))
assert (n1, n2, n3) == (1, 1, 1)
con.close()