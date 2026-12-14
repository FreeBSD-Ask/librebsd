# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b022：V68 11.5.2「退出声明的两条理由」。
ref 10126 登记 claim：两条理由——投入过多（官僚负担）＋回报不足（新开发者回报不足），两点并列。
动态 id + 事务 + title 断言。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b022-20261209"
SID = "SRC-ref:10126"
ANCHOR = "url:marc.info/?l=openbsd-misc&m=149119308705465#reasons"
QUOTE = ("We tried it for two years, it was too much effort on the part of the\n"
         "foundation organizers mentors to deal with the bureaucracy involved, and we\n"
         "didn't really see enough\n"
         "return in terms of new developers to the project")
CLAIM_TEXT = (
    "Bob Beck 2017-04-03 退出声明给出两条并列理由：其一为投入过多——「it was too much effort on the part of the "
    "foundation organizers mentors to deal with the bureaucracy involved」（基金会组织者与导师处理其中的官僚程序耗费过多精力）；"
    "其二为回报不足——「we didn't really see enough return in terms of new developers to the project」（未见到给项目带来"
    "足够的新开发者回报）。两条理由并列陈述，投入端（精力成本）与产出端（新血回报）各自成立。"
)
THASH = hashlib.sha256(QUOTE.encode("utf-8")).hexdigest()

rc = duckdb.connect(REFDB, read_only=True)
real = rc.execute("SELECT content FROM fulltext WHERE reference_id='10126'").fetchone()[0]
rc.close()
assert QUOTE in real, "QUOTE 非 ref 10126 fulltext 逐字子串"

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
# raw_source 已存在（b021 建），无需重插
assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 1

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
         "退出声明两条并列理由：官僚负担投入过多＋新开发者回报不足", BY, now, now])
    print("evidence 插入:", evid)

if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d (ref 10126#reasons)" % (cid, evid, n3))
assert (n1, n2, n3) == (1, 1, 1)
con.close()