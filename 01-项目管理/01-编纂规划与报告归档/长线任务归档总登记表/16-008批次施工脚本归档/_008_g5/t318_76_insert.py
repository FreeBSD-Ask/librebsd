# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b116：V68 7.6.1—7.6.5（2026 Capsicumize fts(3)）。
两源：①FreeBSD 提交 e03ed9daeb49（commit message，L1 一手，含 Sponsored by: Google LLC (GSoC 2026)、Reviewed by: asomers）；
②FreeBSD Wiki SummerOfCode2026Projects（11 项，JitendraBhati/Capsicumize fts(3)/AlanSomers）。
2 claim（A 提交供 7.6.1/3/4/5；B wiki 供 7.6.2）。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b116-20261212"


def commit_msg(path):
    import html
    h = open(path, encoding="utf-8", errors="ignore").read()
    m = re.search(r"<div class='commit-subject'>(.*?)</div>\s*<div class='commit-msg'>(.*?)</div>", h, re.S)
    subj = re.sub(r"<[^>]+>", "", m.group(1)); body = re.sub(r"<[^>]+>", "\n", m.group(2))
    txt = html.unescape(subj + "\n" + body)
    txt = "\n".join(x for x in (l.strip() for l in txt.split("\n")) if x)
    # 软换行合并（单 \n 后接非空行 → 空格）
    txt = re.sub(r"(?<=\S)\n(?=\S)", " ", txt)
    return txt.strip()


def clean_html_wiki(path):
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


FT_A = commit_msg("script/_008_g5/commit_e03ed9daeb49.html")
FT_B = clean_html_wiki("script/_008_g5/soc2026proj.html")

URL_A = "https://cgit.freebsd.org/src/commit/?id=e03ed9daeb49"
TITLE_A = "fts: refactor to use fd-relative operations internally (FreeBSD src commit e03ed9daeb49)"
BIB_A = "FreeBSD src. commit e03ed9daeb49: fts: refactor to use fd-relative operations internally[EB/OL]. 2026. " + URL_A + "."
Q_A = {
    "title": "fts: refactor to use fd-relative operations internally",
    "capsmode": "1. Capsicum capability mode where path-based operations fail",
    "traversal": "This is a preparatory change for fts_openat() which will allow callers to provide a pre-opened directory fd, enabling fts(3) traversal inside Capsicum capability mode.",
    "sponsor": "Sponsored by:	Google LLC (GSoC 2026)",
    "review": "Reviewed by:	asomers, jillest",
    "pr": "https://github.com/freebsd/freebsd-src/pull/2278",
}
for k, q in Q_A.items():
    assert q in FT_A, "A quote 非逐字[%s]: %s" % (k, q[:60])

URL_B = "https://wiki.freebsd.org/SummerOfCode2026Projects"
TITLE_B = "FreeBSD Summer of Code 2026 Projects"
BIB_B = "The FreeBSD Project. FreeBSD Summer of Code 2026 Projects[EB/OL]. 2026. " + URL_B + "."
Q_B = {
    "count": "This year, eleven proposals were accepted:",
    "proj": "Capsicumize fts(3)",
    "stu": "JitendraBhati",
    "men": "AlanSomers",
}
for k, q in Q_B.items():
    assert q in FT_B, "B quote 非逐字[%s]: %s" % (k, q[:60])

CLAIM_A = (
    "FreeBSD GSoC 2026 项目 Capsicumize fts(3) 的核心提交 e03ed9daeb49（学生 Jitendra Bhati，导师 Alan Somers / asomers）"
    "把 fts(3) 内部操作改为 fd-relative：以 _openat()/_fstatfs() 替换 _open()/statfs()、新增 FTSENT.fts_dirfd，使调用者可用"
    "pre-opened directory fd 在 Capsicum capability mode 内遍历（path-based operations 在能力模式下失败），并为 fts_openat() 铺路；"
    "提交明标“Sponsored by: Google LLC (GSoC 2026)”“Reviewed by: asomers, jillest”，是 GSoC 归属的直接证据。"
)
CLAIM_B = (
    "FreeBSD GSoC 2026（十一项录取）含“Capsicumize fts(3)”项目：学生 Jitendra Bhati，导师 Alan Somers——2026 年是 Capsicum 线"
    "在 GSoC 内的末届参与（本卷所见）。"
)

rc = duckdb.connect(REFDB)
refs = {}
for key, (title, author, url, fmt, bib, yraw, method, content) in {
    "A": (TITLE_A, "FreeBSD src (commit)", URL_A, "commit", BIB_A, "2026", "web_fetch_curl", FT_A),
    "B": (TITLE_B, "The FreeBSD Project", URL_B, "project_page", BIB_B, "2026", "web_fetch_curl", FT_B),
}.items():
    RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, title, author, 2026, url, "primary", fmt, "ok", bib, yraw, now, now, method])
    rc.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at,encoding,line_ending) "
        "VALUES (?,?,?,?,?,?,?,?)",
        ["FT-NULL-" + RID, RID, content, len(content), method, now, "UTF-8", "LF"])
    bid = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM fulltext_blocks").fetchone()[0] + 1)
    rc.execute(
        "INSERT INTO fulltext_blocks(id,reference_id,block_index,block_index_raw,block_type,block_level,"
        "block_content,block_page,block_context,char_offset_start,char_offset_end) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [bid, RID, "0", "0", "paragraph", "1", content, "", "", 0, len(content)])
    refs[key] = RID
    print("ref", key, RID, "chars", len(content))
rc.close()

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")


def add_source(key, title, basis, sha, src_date, prec, author, org):
    SID = "SRC-ref:" + refs[key]
    if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
        con.execute(
            "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
            "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
            "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [SID, "ref", REFDB, "references", refs[key], title, "official_doc", "web", basis, src_date, prec,
             author, org, True, True, False,
             URL_A if key == "A" else URL_B, now, "web_fetch_curl", False, now, now, "db_fulltext", sha])
        print("raw_source", key)


add_source("A", TITLE_A, "FreeBSD src 提交 e03ed9daeb49（commit message，含 Sponsored by: Google LLC (GSoC 2026)）", hashlib.sha256(FT_A.encode()).hexdigest(), "2026-10-02", "day", "FreeBSD src", "FreeBSD Project")
add_source("B", TITLE_B, "FreeBSD Wiki 2026 GSoC 项目列表（11 项）", hashlib.sha256(FT_B.encode()).hexdigest(), "2026-12-31", "year", "The FreeBSD Project", "FreeBSD Project")


def get_claim(text):
    row = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [text]).fetchone()
    if row:
        print("claim 已存在", row[0]); return row[0]
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L1','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, text, BY, BY, now, now])
    print("claim", cid); return cid


cidA = get_claim(CLAIM_A)
cidB = get_claim(CLAIM_B)

EVS = [
    (cidA, "A", "url#title", Q_A["title"], "提交标题：fts 内部改 fd-relative"),
    (cidA, "A", "url#capsmode", Q_A["capsmode"], "Capsicum capability mode 下 path-based 操作失败"),
    (cidA, "A", "url#traversal", Q_A["traversal"], "为 fts_openat() 铺路，使 fts(3) 可在能力模式内遍历"),
    (cidA, "A", "url#sponsor", Q_A["sponsor"], "资助标注：Google LLC (GSoC 2026)"),
    (cidA, "A", "url#review", Q_A["review"], "评审：asomers、jillest"),
    (cidB, "B", "url#count", Q_B["count"], "2026 年 FreeBSD GSoC 录取 11 项"),
    (cidB, "B", "url#proj", Q_B["proj"], "项目：Capsicumize fts(3)"),
    (cidB, "B", "url#stu", Q_B["stu"], "学生 Jitendra Bhati"),
    (cidB, "B", "url#men", Q_B["men"], "导师 Alan Somers"),
]
evids = []
for cid, key, anchor, quote, fact in EVS:
    SID = "SRC-ref:" + refs[key]
    row = con.execute("SELECT evidence_id FROM evidence WHERE anchor=? AND quote=?", [anchor, quote]).fetchone()
    if row:
        evids.append((cid, row[0])); print("已存在:", row[0]); continue
    me = con.execute("SELECT MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    evid = "EV-SUP-%06d" % (me + 1)
    con.execute(
        "INSERT INTO evidence(evidence_id,source_id,anchor,quote,quote_lang,fact_text,evidence_kind,"
        "event_date,event_date_precision,confidence,extracted_by,extraction_review,created_at,updated_at,link_status) "
        "VALUES (?,?,?,?,'en',?,'quote','2026-10-02','day',0.95,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, BY, now, now])
    evids.append((cid, evid)); print("插入:", evid)
for cid, evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
print("FINAL claimA=%s claimB=%s refs=%s evidences=%d" % (cidA, cidB, refs, len(evids)))
for cid in (cidA, cidB):
    n = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
    first = con.execute("""SELECT rs.source_id FROM claim_evidence ce JOIN evidence e ON e.evidence_id=ce.evidence_id
        JOIN raw_source rs ON rs.source_id=e.source_id WHERE ce.claim_id=? ORDER BY rs.source_id LIMIT 1""", [cid]).fetchone()
    print(cid, "links", n, "first_src", first[0] if first else None)
con.close()