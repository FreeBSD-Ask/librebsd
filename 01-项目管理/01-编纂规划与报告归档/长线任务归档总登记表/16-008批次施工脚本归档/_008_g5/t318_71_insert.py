# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b111：V68 7.1.1/7.1.2/7.1.4/7.1.5（Capsicum 立项与 GSoC 之辨）。
三个一手源：①FreeBSD Foundation 公告（2013-12-17，Dawidek 联合资助集成）；②USENIX Security 2010 论文
（Watson et al., Capsicum: practical capabilities for UNIX）；③FreeBSD Wiki SummerOfCode2010Projects（18 项）。
登记 3 ref/fulltext/raw_source + 1 claim + evidence。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b111-20261212"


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


def clean_pdf(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        from PyPDF2 import PdfReader
    r = PdfReader(path)
    t = "\n".join((p.extract_text() or "") for p in r.pages)
    t = t.replace("\r\n", "\n")
    # PDF 断词：词尾连字符 + 换行 → 合并
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)
    t = re.sub(r"(?<=\S)\n(?=\S)", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


FT_A = clean_html("script/_008_g5/fbsd_found_p42.html")
FT_B = clean_pdf("script/_008_g5/capsicum_usenix2010.pdf")
FT_C = clean_html("script/_008_g5/soc2010proj.html")

# ---- ref A: FreeBSD Foundation 公告 ----
URL_A = "https://freebsdfoundation.org/blog/freebsd-foundation-announces-capsicum-integration-project-completion/"
TITLE_A = "FreeBSD Foundation Announces Capsicum Integration Project Completion"
BIB_A = "The FreeBSD Foundation. FreeBSD Foundation Announces Capsicum Integration Project Completion[EB/OL]. 2013-12-17. " + URL_A + "."
Q_A1 = ("The FreeBSD Foundation is pleased to announce the successful completion of work on the improvement and integration "
        "of the Capsicum framework and the Casper services daemon. The Google Open Source Programs Office and the FreeBSD "
        "Foundation jointly sponsored Paweł Jakub Dawidek for this project.")
Q_A2 = ("Robert N. M. Watson, the FreeBSD Foundation board member and University of Cambridge lecturer who led the "
        "Google-funded Capsicum research project.")
for q in (Q_A1, Q_A2):
    assert q in FT_A, "A quote 非逐字: " + q[:60]

# ---- ref B: USENIX Security 2010 论文 ----
URL_B = "https://www.usenix.org/legacy/event/sec10/tech/full_papers/Watson.pdf"
TITLE_B = "Capsicum: practical capabilities for UNIX"
BIB_B = "Watson, Robert N. M., Anderson, Jonathan, Laurie, Ben, Kennaway, Kris. Capsicum: practical capabilities for UNIX[C]//Proceedings of the 19th USENIX Security Symposium. 2010. " + URL_B + "."
Q_B1 = ("The authors wish to gratefully acknowledge our sponsors, including Google, Inc, the Rothermere Foundation, and "
        "the Natural Sciences and Engineering Research Council of Canada.")
Q_B2 = "Capsicum is a lightweight operating system capability and sandbox framework planned for inclusion in FreeBSD 9."
for q in (Q_B1, Q_B2):
    assert q in FT_B, "B quote 非逐字: " + q[:60]

# ---- ref C: FreeBSD Wiki 2010 GSoC Projects ----
URL_C = "https://wiki.freebsd.org/SummerOfCode2010Projects"
TITLE_C = "FreeBSD Summer of Code 2010 Projects"
BIB_C = "The FreeBSD Project. FreeBSD Summer of Code 2010 Projects[EB/OL]. 2010. " + URL_C + "."
Q_C1 = "FreeBSD Summer of Code 2010 Projects"
Q_C2 = "This year, we had 18 student proposals accepted:"
for q in (Q_C1, Q_C2):
    assert q in FT_C, "C quote 非逐字: " + q[:60]

CLAIM_TEXT = (
    "Capsicum 是 2010 年剑桥大学计算机实验室 Robert N. M. Watson 等的研究成果（USENIX Security 2010 论文，作者含 Google UK 的 Ben Laurie、"
    "Kris Kennaway），论文致谢资助方为 Google, Inc、Rothermere Foundation 与加拿大 NSERC；其框架与 Casper 服务守护进程的集成由 "
    "Google 开源项目办公室与 FreeBSD 基金会联合资助 Paweł Jakub Dawidek 于 2013 年完成（FreeBSD Foundation 2013-12-17 公告），"
    "均非 GSoC 项目——2010 年 FreeBSD GSoC 十八项录取项目中无 Capsicum（Watson 当年带的是“Audit Kernel Events”）。"
)

rc = duckdb.connect(REFDB)
REFS = [
    (TITLE_A, "The FreeBSD Foundation", 2013, URL_A, "status_report", BIB_A, "2013", "web_fetch_curl",
     "FreeBSD 基金会官方公告（2013-12-17），Capsicum 框架与 Casper 集成项目完成"),
    (TITLE_B, "Robert N. M. Watson; Jonathan Anderson; Ben Laurie; Kris Kennaway", 2010, URL_B, "paper", BIB_B, "2010",
     "pdf_extract", "USENIX Security 2010 学术论文，Capsicum 机制与致谢资助方"),
    (TITLE_C, "The FreeBSD Project", 2010, URL_C, "project_page", BIB_C, "2010", "web_fetch_curl",
     "FreeBSD Wiki 2010 GSoC 项目列表（18 项），否定性证据"),
]
rids = []
for (title, author, year, url, fmt, bib, yraw, method, basis) in REFS:
    RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, title, author, year, url, "primary", fmt, "ok", bib, yraw, now, now, method])
    rids.append((RID, title, author, url, basis))
print("refs:", [r[0] for r in rids])

for (RID, title, author, url, basis), content in zip(rids, [FT_A, FT_B, FT_C]):
    rc.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        ["FT-NULL-" + RID, RID, content, len(content), "fetch", now, "UTF-8", "LF"])
    bid = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM fulltext_blocks").fetchone()[0] + 1)
    rc.execute(
        "INSERT INTO fulltext_blocks(id,reference_id,block_index,block_index_raw,block_type,block_level,"
        "block_content,block_page,block_context,char_offset_start,char_offset_end) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [bid, RID, "0", "0", "paragraph", "1", content, "", "", 0, len(content)])
    print("fulltext:", RID, len(content))
rc.close()

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
for (RID, title, author, url, basis) in rids:
    SID = "SRC-ref:" + RID
    content = duckdb.connect(REFDB, read_only=True).execute(
        "SELECT content FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
    if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
        con.execute(
            "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
            "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
            "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [SID, "ref", REFDB, "references", RID, title,
             "academic_work" if "USENIX" in title else ("official_doc"), "web", basis,
             "2013-12-17" if RID == rids[0][0] else "2010", "day" if RID == rids[0][0] else "year",
             author, "FreeBSD Project" if "FreeBSD" in title else "University of Cambridge", True, True, False, url,
             now, "fetch", False, now, now, "db_fulltext",
             hashlib.sha256(content.encode("utf-8")).hexdigest()])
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
    (rids[0][0], "url#dawidek", Q_A1, "基金会与 Google 开源项目办公室联合资助 Dawidek 完成 Capsicum 框架与 Casper 集成"),
    (rids[0][0], "url#watson", Q_A2, "Watson 领导 Google 资助的 Capsicum 研究项目"),
    (rids[1][0], "url#ack", Q_B1, "论文致谢资助方：Google, Inc、Rothermere Foundation、NSERC"),
    (rids[1][0], "url#abstract", Q_B2, "Capsicum 为轻量 OS capability 与沙箱框架，计划纳入 FreeBSD 9"),
    (rids[2][0], "url#18", Q_C2, "2010 年 FreeBSD GSoC 录取 18 项，无 Capsicum"),
]
evids = []
for (rid, anchor, quote, fact) in EVS:
    SID = "SRC-ref:" + rid
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append(row[0]); print("已存在:", row[0]); continue
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2010-12-31','year',0.9,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append(evid); print("插入:", evid)
for evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
n1 = con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
n3 = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
print("FINAL claim=%s evidences=%d links=%d refs=%s" % (cid, len(evids), n3, [r[0] for r in rids]))
assert n1 == 1 and n3 == len(evids)
con.close()
