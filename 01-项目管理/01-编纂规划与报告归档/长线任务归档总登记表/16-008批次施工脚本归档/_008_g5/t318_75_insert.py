# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b115：V68 7.5.1—7.5.5（2023 基金会实习与 GSoC 之界）。
一手源：FreeBSD Foundation 博文《Meet FreeBSD Foundation 2023 Summer Intern: Jake Freeland》（2023-09-08）。
登记 ref/fulltext/block/raw_source + claim + evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b115-20261212"


def clean_html(path):
    import html
    h = open(path, encoding="utf-8", errors="ignore").read()
    m = re.search(r"<article.*?</article>", h, re.S)
    block = m.group(0) if m else h
    block = re.sub(r"<script.*?</script>", " ", block, flags=re.S)
    block = re.sub(r"<style.*?</style>", " ", block, flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", block)
    t = html.unescape(t)
    lines = [x.strip() for x in t.split("\n") if x.strip()]
    t = "\n".join(lines)
    t = re.sub(r"(?<=\S)\n(?=\S)", " ", t)
    return t.strip()


CONTENT = clean_html("script/_008_g5/fb_jake.html")
TITLE = "Meet FreeBSD Foundation 2023 Summer Intern: Jake Freeland"
URL = "https://freebsdfoundation.org/blog/meet-freebsd-foundation-2023-summer-intern-jake-freeland/"
BIB = "The FreeBSD Foundation. Meet FreeBSD Foundation 2023 Summer Intern: Jake Freeland[EB/OL]. 2023-09-08. " + URL + "."

Q = {
    "hired": "the Foundation hired Jake Freeland, a previous GSoC student, to intern with us for the summer",
    "gsoc2022": "I have worked with the FreeBSD Foundation once before, in 2022, on behalf of the Google Summer of Code initiative.",
    "ktrace": "I started the internship by extending capability violation tracing in FreeBSD\u2019s ktrace facility.",
    "syslogd": "Next, I isolated FreeBSD\u2019s system logging utility, syslogd, in a Capsicum security sandbox.",
    "root": "The syslogd daemon runs with root privileges, so it is a high profile target for security attacks.",
}
for k, q in Q.items():
    assert q in CONTENT, "quote 非清洗全文逐字子串[%s]: %s" % (k, q[:60])

CLAIM_TEXT = (
    "Jake Freeland 2023 年的 Capsicum 工作出自 FreeBSD 基金会夏季实习（2023-09-08 博文《Meet FreeBSD Foundation 2023 Summer Intern》），"
    "非 GSoC：基金会雇他做暑期实习（Jake 是前任 GSoC 学生，2022 年以 Google Summer of Code 名义与基金会合作）；实习内容为扩展 ktrace 的"
    "能力违例追踪、并把以 root 权限运行的 syslogd 隔离进 Capsicum 安全沙箱——经费出自基金会，与 GSoC（Google 资助）分属两源。"
)

rc = duckdb.connect(REFDB)
RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
rc.execute(
    'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
    'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
    [RID, TITLE, "The FreeBSD Foundation", 2023, URL, "primary", "blog", "ok", BIB, "2023", now, now,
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
        [SID, "ref", REFDB, "references", RID, TITLE, "official_doc", "web",
         "FreeBSD 基金会官方博客（2023-09-08），2023 夏季实习生 Jake Freeland 访谈", "2023-09-08", "day",
         "The FreeBSD Foundation", "FreeBSD Foundation", True, True, False, URL, now, "web_fetch_curl", False, now, now,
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
    ("url#hired", Q["hired"], "基金会雇 Jake 做夏季实习（前任 GSoC 学生）"),
    ("url#gsoc2022", Q["gsoc2022"], "2022 年为 GSoC；2023 年为实习——两源"),
    ("url#ktrace", Q["ktrace"], "实习先扩展 ktrace 能力违例追踪"),
    ("url#syslogd", Q["syslogd"], "把 syslogd 隔离进 Capsicum 安全沙箱"),
    ("url#root", Q["root"], "syslogd 以 root 运行，是高价值攻击目标"),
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
        "VALUES (?,?,?,?,'en',?,'quote','2023-09-08','day',0.95,?,'checked',?,?,'linked')",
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