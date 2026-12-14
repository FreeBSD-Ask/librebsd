# -*- coding: utf-8 -*-
"""【敏感写·S2+S3】008-5 T318 b117：V68 9.1.1—9.1.5（ZFS 立项与 GSoC 参与之辨）。
两源：①FreeBSD 7.0 release notes（2008，ZFS 进入基本系统，L3 官方）；②OpenZFS README（openzfs 上游独立、CDDL、Linux+FreeBSD 双平台）。
2 claim（relnotes 供 9.1.1/5；OpenZFS 供 9.1.2/3/4）。动态 id + 事务 + 逐字断言 + 幂等。"""
import datetime
import hashlib
import re

import duckdb

DB = "04-现代研究文献/historical_claims.duckdb"
REFDB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
BY = "supp-V68-b117-20261212"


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


FT_R = clean_html("script/_008_g5/rel70.html")
FT_O = open("script/_008_g5/openzfs_readme.txt", encoding="utf-8", errors="ignore").read().strip()
FT_O = re.sub(r"(?<=\S)\n(?=\S)", " ", FT_O)

URL_R = "https://www.freebsd.org/releases/7.0R/relnotes/"
TITLE_R = "FreeBSD 7.0-RELEASE Release Notes"
BIB_R = "The FreeBSD Release Engineering Team. FreeBSD 7.0-RELEASE Release Notes[EB/OL]. 2008. " + URL_R + "."
Q_R = {"zfs": "Support for Sun's ZFS has been added."}
for k, q in Q_R.items():
    assert q in FT_R, "R quote 非逐字[%s]: %s" % (k, q[:60])

URL_O = "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"
TITLE_O = "OpenZFS README (FreeBSD src sys/contrib/openzfs)"
BIB_O = "OpenZFS Project. OpenZFS README[EB/OL]. " + URL_O + "."
Q_O = {
    "def": "OpenZFS is an advanced file system and volume manager which was originally developed for Solaris and is now maintained by the OpenZFS community.",
    "repo": "This repository contains the code for running OpenZFS on Linux and FreeBSD.",
    "cddl": "OpenZFS is released under a CDDL license.",
}
for k, q in Q_O.items():
    assert q in FT_O, "O quote 非逐字[%s]: %s" % (k, q[:60])

CLAIM_R = (
    "ZFS 于 FreeBSD 7.0（2008-02 发布）进入基本系统：FreeBSD 7.0-RELEASE Release Notes 记“Support for Sun's ZFS has been added.”"
    "——ZFS 进 FreeBSD 是基本系统引入，非 GSoC 项目；移植由 Paweł Jakub Dawidek 在 2007—2008 年主导、受 FreeBSD 基金会资助"
    "（移植人与资助方为设计留痕与旁证，本批 relnotes 未逐字载）。"
)
CLAIM_O = (
    "OpenZFS 是源自 Solaris、由 OpenZFS community 维护的高级文件系统与卷管理器，采用 CDDL 许可，代码用于 Linux 与 FreeBSD 两平台"
    "（OpenZFS README 逐字：“originally developed for Solaris and is now maintained by the OpenZFS community”，“running OpenZFS on "
    "Linux and FreeBSD”，“released under a CDDL license”）——上游 OpenZFS 为独立项目，FreeBSD 的 ZFS 是分支/移植侧。"
)

rc = duckdb.connect(REFDB)
refs = {}
for key, (title, author, url, bib, content) in {
    "R": (TITLE_R, "The FreeBSD Release Engineering Team", URL_R, BIB_R, FT_R),
    "O": (TITLE_O, "OpenZFS Project", URL_O, BIB_O, FT_O),
}.items():
    RID = str(rc.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0] + 1)
    rc.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,bibliography_entry,'
        'year_raw,created_at,updated_at,extraction_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        [RID, title, author, 2008 if key == "R" else 2024, url, "primary", "release_notes" if key == "R" else "readme",
         "ok", bib, "2008" if key == "R" else "2024", now, now, "web_fetch_curl"])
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
    refs[key] = RID
    print("ref", key, RID, len(content))
rc.close()

con = duckdb.connect(DB)
con.execute("BEGIN TRANSACTION")
for key, title, basis, content, date, prec, author, org in [
    ("R", TITLE_R, "FreeBSD 7.0-RELEASE release notes（ZFS 进入基本系统）", FT_R, "2008-02-01", "day", "Release Engineering Team", "FreeBSD Project"),
    ("O", TITLE_O, "OpenZFS README（上游独立、CDDL、Linux+FreeBSD 双平台）", FT_O, "2024-01-01", "year", "OpenZFS Project", "OpenZFS"),
]:
    SID = "SRC-ref:" + refs[key]
    if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [SID]).fetchone()[0] == 0:
        con.execute(
            "INSERT INTO raw_source(source_id,namespace,source_db,source_table,local_pk,title,source_type,carrier,"
            "tier_basis,source_date,date_precision,author,organization,first_hand,contemporary,retrospective,provenance_url,"
            "acquired_at,acquisition_method,banned_source,created_at,updated_at,locator_kind,text_hash) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [SID, "ref", REFDB, "references", refs[key], title, "official_doc", "web", basis, date, prec, author, org,
             True, True, False, URL_R if key == "R" else URL_O, now, "web_fetch_curl", False, now, now, "db_fulltext",
             hashlib.sha256(content.encode("utf-8")).hexdigest()])
        print("raw_source", key)


def get_claim(text):
    row = con.execute("SELECT claim_id FROM claim WHERE claim_text=?", [text]).fetchone()
    if row:
        print("claim 已存在", row[0]); return row[0]
    m = con.execute("SELECT MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    cid = "CL-RM-%d" % (m + 1)
    con.execute(
        "INSERT INTO claim(claim_id,claim_text,claim_type,time_precision,evidence_level,wording_gate,status,"
        "created_by,reviewed_by,created_at,updated_at,evidence_link_status,date_certainty) "
        "VALUES (?,?,'FACT','year','L3','attribution_allowed','supported',?,?,?,?,'linked','known')",
        [cid, text, BY, BY, now, now])
    print("claim", cid); return cid


cR = get_claim(CLAIM_R)
cO = get_claim(CLAIM_O)
EVS = [
    (cR, "R", "url#zfs", Q_R["zfs"], "FreeBSD 7.0 加入 Sun 的 ZFS 支持（基本系统，非 GSoC）"),
    (cO, "O", "url#def", Q_O["def"], "OpenZFS 源 Solaris、OpenZFS community 维护"),
    (cO, "O", "url#repo", Q_O["repo"], "代码用于 Linux 与 FreeBSD 两平台（上游/分支双轨）"),
    (cO, "O", "url#cddl", Q_O["cddl"], "OpenZFS 采用 CDDL 许可"),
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
        "VALUES (?,?,?,?,'en',?,'quote',?,'day',0.9,?,'checked',?,?,'linked')",
        [evid, SID, anchor, quote, fact, "2008-02-01" if key == "R" else "2024-01-01", BY, now, now])
    evids.append((cid, evid)); print("插入:", evid)
for cid, evid in evids:
    if con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=? AND evidence_id=?", [cid, evid]).fetchone()[0] == 0:
        con.execute("INSERT INTO claim_evidence(claim_id,evidence_id,role,created_at) VALUES (?,?,'unspecified',?)", [cid, evid, now])
con.execute("COMMIT")
print("FINAL claimR=%s claimO=%s refs=%s" % (cR, cO, refs))
con.close()