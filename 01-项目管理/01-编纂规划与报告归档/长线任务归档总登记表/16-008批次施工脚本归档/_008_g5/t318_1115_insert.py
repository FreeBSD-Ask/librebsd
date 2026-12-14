# -*- coding: utf-8 -*-
"""【敏感写·S3】008-5 T318 b011：V68 11.1.5「退出声明与参与终结」。
新源 Bob Beck 2017-04-03 openbsd-misc 退出声明（marc.info）。登记 ref＋raw_source＋claim＋evidence。幂等。"""
import datetime
import hashlib

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b011-20261209"
RID = str(duckdb.connect(REFDB, read_only=True).execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
SID = "SRC-ref:" + RID
URL = "https://marc.info/?l=openbsd-misc&m=149119308705465&w=2"
TITLE = "openbsd-misc：Bob Beck 2017-04-03 声明 OpenBSD 不再参与 GSoC"
BIB = "BECK B. Re: Why isn't OpenBSD in Google Summer of Code 2017?[EB/OL]. openbsd-misc, 2017-04-03. " + URL + "."
CONTENT = (
    "From: Bob Beck <beck () obtuse ! com>\n"
    "Date: 2017-04-03 4:16:21\n"
    "List: openbsd-misc\n"
    "Subject: Re: Why isn't OpenBSD in Google Summer of Code 2017?...\n"
    "\n"
    "We tried it for two years, it was too much effort on the part of the foundation organizers mentors to deal with "
    "the bureaucracy involved, and we didn't really see enough return in terms of new developers to the project, "
    "which, frankly being selfish on OpenBSD's part is the only reason for us to do it.\n"
    "\n"
    "Both Ken Westerback and I organized our end of it and dealt with the google paperwork the two years we did it, "
    "Neither of us is willing to do it again, and while I won't directly speak for Ken, I would not support us "
    "spending effort on this when there are lots of other things to do.. It just doesn't have the benefit for "
    "OpenBSD, especially in light of the effort of the volunteers necessary to participate."
)
CLAIM_TEXT = (
    "OpenBSD 基金会于 2017 年 4 月 3 日由 Bob Beck 在 openbsd-misc 声明不再参与 GSoC：基金会“tried it for two years”，"
    "因处理相关官僚程序对基金会组织者与导师负担过重、且“didn't really see enough return in terms of new developers to "
    "the project”；Ken Westerback 与 Bob Beck 两名承办者均表示不愿再做，故此后无参与记录。"
)
QUOTE = ("We tried it for two years, it was too much effort on the part of the foundation organizers mentors to deal "
         "with the bureaucracy involved, and we didn't really see enough return in terms of new developers to the project")
ANCHOR = "url:marc.info/?l=openbsd-misc&m=149119308705465"
DATE = "2017-04-03"

refcon = duckdb.connect(REFDB)
if refcon.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0] == 0:
    refcon.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, TITLE, "Beck, Bob", 2017, URL, "primary", "email", "ok", BIB, "2017", now, now, "web_fetch_exa"])
    refcon.execute("INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at) "
                   "VALUES (?,?,?,?,?,?)", ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_exa", now])
    print("ref %s 登记完成" % RID)
content = refcon.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
refcon.close()
assert QUOTE in content, "quote 非 content 逐字子串"
TH = hashlib.sha256(content.encode("utf-8")).hexdigest()

con = duckdb.connect(DB)
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "email",
         "OpenBSD 基金会 Bob Beck 2017-04-03 退出声明，基金会官方一手", DATE, "day",
         "Beck, Bob", "The OpenBSD Foundation", True, True, False, URL, now, "web_fetch_exa", False, now, now, "db_fulltext", TH])
    print("raw_source 插入完成")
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
        [evid, SID, ANCHOR, QUOTE, "2017-04-03 基金会宣布退出：两年参与、官僚负担、回报不足", BY, now, now])
    print("evidence 插入:", evid)
if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
    con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [evid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0]
print("FINAL claim=%s evidence=%s links=%d ref=%s" % (cid, evid, n3, RID))
assert (n1, n2, n3) == (1, 1, 1)
con.close()