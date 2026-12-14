# -*- coding: utf-8 -*-
"""008-9 T305/T306/T307：V40.1.1.4 登记（Net/2 许可与来源重排）。

写库授权：ykla 2026-12-09「批准联网查证写库」。references 按 URL 查重后复用或新建，
claim 在 historical_claims 内一事务动态取号并断言唯一。
"""
import datetime
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
TODAY = datetime.date.today().isoformat()

SRC = [
    dict(url="https://www.tuhs.org/cgi-bin/utree.pl?file=Net2", title="Net/2 源码目录页（TUHS）",
         author="Toomey W", year=1991, org="The Unix Heritage Society",
         entry="Toomey W. Net/2 source tree[EB/OL]. TUHS. https://www.tuhs.org/cgi-bin/utree.pl?file=Net2.",
         stype="web_archive", carrier="web", layer=3, fh=False, cont=False, sdate="1991",
         quote="Berkeley and BSDi agreed to stop distributing the following files from Net/2:",
         lang="en", edate="1994", conf=0.8),
    dict(url="http://ftp.netbsd.org/pub/NetBSD/misc/release/BSD/BSD-Net2", title="BSD Networking Release 2 announcement",
         author="Bostic K", year=1991, org="CSRG, University of California at Berkeley",
         entry="Bostic K. BSD Networking Release 2 announcement[EB/OL]. 1991-07-03.",
         stype="mail_usenet", carrier="email", layer=1, fh=True, cont=True, sdate="1991",
         quote="may be freely redistributed without further charge. No previous license, either from AT&T or Berkeley is required.",
         lang="en", edate="1991-07-03", conf=0.95),
    dict(url="https://law.justia.com/cases/federal/district-courts/FSupp/832/790/1428569/", title="Unix System Laboratories v. Berkeley Software, 832 F. Supp. 790 (D.N.J. 1993)",
         author="Court D N J", year=1993, org="U.S. District Court for the District of New Jersey",
         entry="Unix System Laboratories v. Berkeley Software, 832 F. Supp. 790 (D.N.J. 1993).",
         stype="official_doc", carrier="doc_official", layer=1, fh=True, cont=False, sdate="1993",
         quote="Berkeley began licensing and distributing Net2 in June 1991.",
         lang="en", edate="1993-09-08", conf=0.95),
    dict(url="https://iso.netbsd.org/pub/NetBSD/misc/release/BSD/4.4BSD", title="4.4BSD release notes (June 1, 1993)",
         author="CSRG", year=1993, org="Computer Systems Research Group, UC Berkeley",
         entry="CSRG. 4.4BSD release notes[EB/OL]. 1993-06-01.",
         stype="official_doc", carrier="doc_official", layer=1, fh=True, cont=True, sdate="1993",
         quote="the University has voluntarily decided to withhold the distribution of 4.4BSD-Lite until the lawsuit is resolved.",
         lang="en", edate="1993-06-01", conf=0.95),
    dict(url="https://www.freebsd.org/copyright/license/", title="The 4.4BSD Copyright（含 1999-07-22 许可修订）",
         author="FreeBSD Project", year=1994, org="The FreeBSD Project",
         entry="FreeBSD Project. The 4.4BSD Copyright[EB/OL]. https://www.freebsd.org/copyright/license/.",
         stype="official_doc", carrier="web", layer=1, fh=True, cont=False, sdate="1994",
         quote="Effective immediately, licensees and distributors are no longer required to include the acknowledgement within advertising materials.",
         lang="en", edate="1999-07-22", conf=0.9),
]

CLAIM_TEXT = ("Net/2（1991 年 6 月）以伯克利版权发布，公告称可免费再分发且无须 AT&T 或伯克利的前置许可；"
              "但 USL 于 1992 年起诉伯克利与 BSDi，指 Net/2 含 32V 代码；4.4BSD 发行说明记因诉讼而暂缓 4.4BSD-Lite；"
              "1994 年和解后伯克利与 BSDi 停止分发若干被指文件。技术后果是代码来源须逐段重核、署名惯例改按伯克利四条款许可"
              "（含广告署名条款，1999 年 7 月 22 日由 UC 正式删除）执行。")


def ref_lookup_or_create():
    con = duckdb.connect(FT)
    ids = []
    try:
        con.execute("BEGIN TRANSACTION")
        for r in SRC:
            hit = con.execute("SELECT id FROM reference WHERE source_url=?", [r["url"]]).fetchall()
            if hit:
                ids.append(hit[0][0])
                continue
            mx = int(con.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0])
            rid = str(mx + 1)
            assert con.execute("SELECT count(*) FROM reference WHERE id=?", [rid]).fetchone()[0] == 0
            con.execute(
                "INSERT INTO reference (id, format, title, author, year, source_url, bibliography_entry, "
                "download_date, ocr_status, status, created_at, updated_at, year_raw, extraction_status) "
                "VALUES (?, 'web', ?, ?, ?, ?, ?, ?, 'ocr_pending', 'kaoju_new', ?, ?, ?, 'extracted')",
                [rid, r["title"], r["author"], r["year"], r["url"], r["entry"], TODAY, NOW, NOW, str(r["year"])])
            ids.append(rid)
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()
    return ids


def write_claims(rids):
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev_ids = []
        for i, (rid, r) in enumerate(zip(rids, SRC)):
            src = f"SRC-ref:{rid}"
            if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 0:
                con.execute(
                    "INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, carrier, "
                    "source_layer, source_date, date_precision, author, organization, first_hand, contemporary, "
                    "provenance_url, acquired_at, created_at, updated_at) "
                    "VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                    [src, rid, r["title"], r["stype"], r["carrier"], r["layer"], r["sdate"], r["author"], r["org"],
                     r["fh"], r["cont"], r["url"], NOW, NOW, NOW])
            ev = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == 0
            con.execute(
                "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, "
                "confidence, extracted_by, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                [ev, src, f"ref{rid}#web", r["quote"], r["lang"], r["edate"], r["conf"], NOW, NOW])
            ev_ids.append(ev)
        con.execute(
            "INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) "
            "VALUES (?, ?, 'L3', '法院文书与官方发行说明相互印证', 'supported', '008-9', ?, ?)",
            [cid, CLAIM_TEXT, NOW, NOW])
        for ev in ev_ids:
            con.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)",
                        [cid, ev, NOW])
        con.execute("COMMIT")
        print("WROTE", cid, ev_ids)
        return cid
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()


def main():
    rids = ref_lookup_or_create()
    print("ref ids", rids)
    cid = write_claims(rids)
    con = duckdb.connect(HC, read_only=True)
    n, d = con.execute("SELECT count(*), count(DISTINCT claim_id) FROM claim WHERE claim_id=?", [cid]).fetchone()
    e = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
    con.close()
    assert n == d == 1 and e == len(SRC), (n, d, e)
    print("verified", cid, "links", e)


if __name__ == "__main__":
    main()
