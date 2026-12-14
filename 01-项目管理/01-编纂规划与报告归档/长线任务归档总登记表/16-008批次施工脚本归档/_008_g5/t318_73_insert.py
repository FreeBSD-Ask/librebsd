# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b113：V68 7.3.1—7.3.5（2013 应用 Capsicum 化）。
一手源：FreeBSD Wiki SummerOfCode2013Projects（2013，15 项，两个 Capsicum 项目：
MariuszZaborski/Write new features for Capsicum/PawelJakubDawidek；DanielPeyrolon/Port data compression services and video codecs to Capsicum/BrooksDavis）。
登记 ref/fulltext/block/raw_source + claim + N evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b113-20261212"


def clean_html(path):
    import html
    h = open(path, encoding="utf-8", errors="ignore").read()
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", h)
    t = html.unescape(t)
    lines = [x.strip() for x in t.split("\n") if x.strip()]
    t = "\n".join(lines)
    t = re.sub(r"(?<=\S)\n(?=\S)", " ", t)
    return t.strip()


CONTENT = clean_html("script/_008_g5/soc2013proj.html")
TITLE = "FreeBSD Summer of Code 2013 Projects"
URL = "https://wiki.freebsd.org/SummerOfCode2013Projects"
BIB = "The FreeBSD Project. FreeBSD Summer of Code 2013 Projects[EB/OL]. 2013. " + URL + "."

Q = {
    "title": "FreeBSD Summer of Code 2013 Projects",
    "count": "This year, we had 15 student proposals accepted:",
    "proj1": "Write new features for Capsicum",
    "stu1": "MariuszZaborski",
    "men1": "PawelJakubDawidek",
    "proj2": "Port data compression services and video codecs to Capsicum",
    "stu2": "DanielPeyrolon",
    "men2": "BrooksDavis",
}
for k, q in Q.items():
    assert q in CONTENT, "quote 非清洗全文逐字子串[%s]: %s" % (k, q[:60])

CLAIM_TEXT = (
    "FreeBSD GSoC 2013 项目（十五项中的两项）围绕 Capsicum：①“Write new features for Capsicum”（学生 Mariusz Zaborski，"
    "导师 Paweł Jakub Dawidek）为 Capsicum 添加新特性；②“Port data compression services and video codecs to Capsicum”"
    "（学生 Daniel Peyrolon，导师 Brooks Davis）把数据压缩服务与视频编解码器移植进 Capsicum 能力沙箱。两项目均属应用/服务层"
    "的用户态改造，非内核框架本体；2013 年是 Capsicum 线在 GSoC 内首次一年两项、且首次从“应用适配”转向“新特性+服务移植”。"
)

rc = duckdb.connect(REFDB)
RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
rc.execute(
    'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
    'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
    [RID, TITLE, "The FreeBSD Project", 2013, URL, "primary", "project_page", "ok", BIB, "2013", now, now,
     "web_fetch_curl"])
rc.execute(
    "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
    "VALUES (?,?,?,?,?,?,?,?)",
    ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_curl", now, "UTF-8", "LF"])
bid = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM fulltext_blocks").fetchone()[0] + 1)
rc.execute(
    "INSERT INTO fulltext_blocks(id,reference_id,block_index,block_index_raw,block_type,block_level,"
    "block_content,block_page,block_context,char_offset_start,char_offset_end) "
    "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
    [bid, RID, "0", "0", "paragraph", "1", CONTENT, "", "", 0, len(CONTENT)])
print("ref+fulltext+block:", RID, "chars:", len(CONTENT))
content = rc.execute("SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
assert content == CONTENT
ref_sha = hashlib.sha256(CONTENT.encode("utf-8")).hexdigest()
rc.close()

SID = "SRC-ref:" + RID
con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
        "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
        "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "wiki",
         "FreeBSD Wiki 2013 GSoC 项目列表（15 项），列学生/提案/导师", "2013-12-31", "year",
         "The FreeBSD Project", "FreeBSD Project", True, True, False, URL, now, "web_fetch_curl", False, now, now,
         "db_fulltext", ref_sha])
    print("raw_source:", SID)
if con.execute("SELECT count(*) FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]:
    cid = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [CLAIM_TEXT]).fetchone()[0]
    print("claim 已存在:", cid)
else:
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, CLAIM_TEXT, BY, BY, now, now])
    print("claim:", cid)

EVS = [
    ("url#count", Q["count"], "2013 年 FreeBSD GSoC 录取 15 项"),
    ("url#proj1", Q["proj1"], "项目一：为 Capsicum 添加新特性"),
    ("url#stu1", Q["stu1"], "学生 Mariusz Zaborski"),
    ("url#men1", Q["men1"], "导师 Paweł Jakub Dawidek（Capsicum 集成者）"),
    ("url#proj2", Q["proj2"], "项目二：数据压缩服务与视频编解码器移植进 Capsicum"),
    ("url#stu2", Q["stu2"], "学生 Daniel Peyrolon"),
    ("url#men2", Q["men2"], "导师 Brooks Davis"),
]
evids = []
for anchor, quote, fact in EVS:
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append(row[0]); print("已存在:", row[0]); continue
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2013-12-31','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append(evid); print("插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s evidences=%d links=%d ref=%s" % (cid, len(evids), n3, RID))
assert n1 == 1 and n3 == len(evids)
con.close()
