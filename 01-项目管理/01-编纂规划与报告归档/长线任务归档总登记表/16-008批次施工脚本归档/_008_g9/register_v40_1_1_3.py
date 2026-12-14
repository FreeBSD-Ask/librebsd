# -*- coding: utf-8 -*-
"""008-9 T305/T306/T307：V40.1.1.3 首批登记（5 来源 + 1 claim + 5 evidence）。

写库授权：ykla 2026-12-09「批准联网查证写库」。水位锁 tag 008-9-V40-1-1-3-fill-20261209，
本批占 CL-RM-499724。引文自联网取回页面逐字摘录（空白归一）。
references 先写（references_fulltext），claim 三表在 historical_claims 内一事务。
"""
import datetime
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
TODAY = datetime.date.today().isoformat()
NOW = datetime.datetime.now().isoformat(timespec="seconds")

CITE = "008-9"
CLAIM_ID = "CL-RM-499724"

REFS = [
    dict(title="1993 BSD Usenet Announcements", author="Toomey W", year=1993, url="https://minnie.tuhs.org/BSD-info/1993-announce.html",
         entry="Toomey W. 1993 BSD Usenet Announcements[EB/OL]. TUHS, 1993.",
         stype="web_archive", carrier="web", layer=3, fh=False, cont=False),
    dict(title="Announcing 386BSD Release 0.1", author="Jolitz W F", year=1992, url="https://www.krsaborio.net/bsd/research/1992/0719.htm",
         entry="Jolitz W F. Announcing 386BSD Release 0.1[EB/OL]. comp.unix.bsd, 1992-07-19.",
         stype="mail_usenet", carrier="email", layer=1, fh=True, cont=True),
    dict(title="386bsd/CONTRIB.TXT（386BSD 源码仓库）", author="386BSD Project", year=1994, url="https://github.com/386bsd/386bsd/blob/2.0/CONTRIB.TXT",
         entry="386BSD Project. CONTRIB.TXT[EB/OL]. 386BSD 源码仓库, 1994-08-05.",
         stype="official_doc", carrier="doc_official", layer=1, fh=True, cont=True),
    dict(title="comp.os.386bsd FAQ (Part 1 of 10)", author="Burgess D", year=1993, url="https://minnie.tuhs.org/94Web/BSD-info/FAQs/genfaq0.txt",
         entry="Burgess D. comp.os.386bsd FAQ (Part 1 of 10)[EB/OL]. 1993-12-27.",
         stype="newsgroup-post", carrier="email", layer=2, fh=True, cont=True),
    dict(title="386BSD Patch Kit Patch Contributors", author="FreeBSD Project", year=2000, url="https://docs-archive.freebsd.org/doc/3.2-RELEASE/usr/share/doc/handbook/handbook291.html",
         entry="FreeBSD Project. 386BSD Patch Kit Patch Contributors[EB/OL]. FreeBSD Handbook 3.2-RELEASE 存档.",
         stype="official_doc", carrier="web", layer=3, fh=False, cont=False),
]

EVID = [
    ("22 Jun 1993 - [ANNOUNCE] Patchkit 0.2.4", "en", "1993-06-22", 0.85),
    ("patch system have been created (see the ROADMAP file).", "en", "1992-07-19", 0.95),
    ("Unofficial FAQs, Patchkits and Bug Lists for Release 0.1:", "en", "1994-08-05", 0.9),
    ("There is an 'unofficial' patchkit which is available from many anonymous FTP sources", "en", "1993-12-27", 0.85),
    ("386BSD Patch Kit Patch Contributors", "en", "2000", 0.7),
]

CLAIM_TEXT = ("386BSD 0.1 的社区补丁以非官方 patchkit 形式积累：Jolitz 的 0.1 公告明言官方与非官方两套补丁体系"
              "（指向 ROADMAP）；386bsd 邮件列表 FAQ 称非官方 patchkit 可自多个匿名 FTP 源取得；FreeBSD 文档存档列"
              "386BSD Patch Kit 补丁贡献者名录；386BSD 1.0 的 CONTRIB.TXT 记非官方 FAQ、patchkit 与 bug 清单由"
              "Jordan Hubbard、Terry Lambert、Nate Williams 维护。")


def write_refs():
    con = duckdb.connect(FT)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute('SELECT max(CAST(id AS INTEGER)) FROM reference').fetchone()[0])
        ids = []
        for i, r in enumerate(REFS, 1):
            rid = str(mx + i)
            assert con.execute('SELECT count(*) FROM reference WHERE id=?', [rid]).fetchone()[0] == 0
            con.execute(
                'INSERT INTO reference (id, format, title, author, year, source_url, bibliography_entry, '
                "download_date, ocr_status, status, created_at, updated_at, year_raw, extraction_status) "
                "VALUES (?, 'web', ?, ?, ?, ?, ?, ?, 'ocr_pending', 'kaoju_new', ?, ?, ?, 'extracted')",
                [rid, r["title"], r["author"], r["year"], r["url"], r["entry"], TODAY, NOW, NOW, str(r["year"])])
            ids.append(rid)
        con.execute("COMMIT")
        return ids
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()


def write_claims(ref_ids):
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [CLAIM_ID]).fetchone()[0] == 0
        ev_ids = []
        for i, (rid, r, (quote, lang, edate, conf)) in enumerate(zip(ref_ids, REFS, EVID)):
            src = f"SRC-ref:{rid}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 0
            con.execute(
                "INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, "
                "carrier, source_layer, source_date, date_precision, author, organization, first_hand, "
                "contemporary, provenance_url, acquired_at, created_at, updated_at) "
                "VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                [src, rid, r["title"], r["stype"], r["carrier"], r["layer"],
                 str(r["year"]), r["author"], r["author"], r["fh"], r["cont"],
                 r["url"], NOW, NOW, NOW])
            ev = f"EV-DB-{3883 + i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == 0
            con.execute(
                "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, "
                "event_date, confidence, extracted_by, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                [ev, src, f"ref{rid}#web", quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(ev)
        con.execute(
            "INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) "
            "VALUES (?, ?, 'L3', '多处同时代文档相互印证（官方公告、FAQ、贡献者名录）', 'supported', ?, ?, ?)",
            [CLAIM_ID, CLAIM_TEXT, CITE, NOW, NOW])
        for ev in ev_ids:
            con.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)",
                        [CLAIM_ID, ev, NOW])
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()


def main():
    ids = write_refs()
    print("references", ids)
    write_claims(ids)
    con = duckdb.connect(HC, read_only=True)
    n, d = con.execute("SELECT count(*), count(DISTINCT claim_id) FROM claim WHERE claim_id=?", [CLAIM_ID]).fetchone()
    e = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [CLAIM_ID]).fetchone()[0]
    con.close()
    assert n == d == 1 and e == 5, (n, d, e)
    print("registered", CLAIM_ID, "evidence links", e)


if __name__ == "__main__":
    main()
