# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.1.6（早期移植者以 386BSD 为基线）登记＋落块＋收口。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
TODAY = datetime.date.today().isoformat()
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.1-386BSD 的历史背景与技术遗产", "1.1.6-早期移植者对 386BSD 的依赖.md")

NEWREF = dict(url="https://www.krsaborio.net/unix-source-code/research/1993/0419.html",
              title="So you say you want an interim release of 386bsd?（NetBSD 0.8 installation notes）",
              author="Demetriou C G", year=1993, org="The NetBSD Project",
              entry="Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19.",
              stype="mail_usenet", carrier="email", layer=1, fh=True, cont=True, sdate="1993",
              quote="The source for NetBSD is derived from 386BSD 0.1, patched with the 0.2.2 patch kit.",
              lang="en", edate="1993-04-19", conf=0.95)

Q1 = "The FreeBSD project had its genesis in the early part of 1993, partially as an outgrowth of the ``Unofficial 386BSD Patchkit'' by the patchkit's last 3 coordinators: Nate Williams, Rod Grimes and myself."
Q2 = "Our original goal was to produce an intermediate snapshot of 386BSD in order to fix a number of problems with it that the patchkit mechanism just was not capable of solving."
Q3 = "386BSD was Bill Jolitz's operating system, which had been up to that point suffering rather severely from almost a year's worth of neglect."

CLAIM_TEXT = ("386BSD 是早期派生项目的共同基线：FreeBSD 手册史载该项目发端于 1993 年“非官方 386BSD Patchkit”，原目标是产出 386BSD 的中间快照以解决 patchkit 无法解决的问题，并记 386BSD 当时已被冷落近一年；"
              "NetBSD 0.8 安装说明亦记其源码取自 386BSD 0.1 并打上 0.2.2 patchkit。依赖关系决定起点工作量分布。")


def main():
    ft = duckdb.connect(FT)
    try:
        ft.execute("BEGIN TRANSACTION")
        hit = ft.execute("SELECT id FROM reference WHERE source_url=?", [NEWREF["url"]]).fetchall()
        if hit:
            rid = hit[0][0]
        else:
            mx = int(ft.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0])
            rid = str(mx + 1)
            assert ft.execute("SELECT count(*) FROM reference WHERE id=?", [rid]).fetchone()[0] == 0
            ft.execute("INSERT INTO reference (id, format, title, author, year, source_url, bibliography_entry, download_date, ocr_status, status, created_at, updated_at, year_raw, extraction_status) VALUES (?, 'web', ?, ?, ?, ?, ?, ?, 'ocr_pending', 'kaoju_new', ?, ?, ?, 'extracted')",
                       [rid, NEWREF["title"], NEWREF["author"], NEWREF["year"], NEWREF["url"], NEWREF["entry"], TODAY, NOW, NOW, "1993"])
        ft.execute("COMMIT")
    except Exception:
        ft.execute("ROLLBACK")
        raise
    finally:
        ft.close()
    print("netbsd ref", rid)

    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [("1579", "ref1579#19", Q1, "en", "2003", 0.9),
              ("1579", "ref1579#20", Q2, "en", "2003", 0.9),
              ("1579", "ref1579#21", Q3, "en", "2003", 0.9),
              (rid, f"ref{rid}#web", NEWREF["quote"], "en", "1993-04-19", 0.95)]
        ev_ids = []
        for i, (r, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{r}"
            if con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 0:
                if r == rid:
                    con.execute("INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, carrier, source_layer, source_date, date_precision, author, organization, first_hand, contemporary, provenance_url, acquired_at, created_at, updated_at) VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                                [src, r, NEWREF["title"], NEWREF["stype"], NEWREF["carrier"], NEWREF["layer"], NEWREF["sdate"], NEWREF["author"], NEWREF["org"], NEWREF["fh"], NEWREF["cont"], NEWREF["url"], NOW, NOW, NOW])
                else:
                    raise AssertionError(src)
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            con.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                        [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '两项目自述与手册史相互印证', 'supported', '008-9', ?, ?)",
                    [cid, CLAIM_TEXT, NOW, NOW])
        for eid in ev_ids:
            con.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        con.execute("COMMIT")
        print("WROTE", cid, ev_ids)
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()

    BLOCK = f"""<!-- DOC_MINE: ref1579#19 -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b004）

FreeBSD 手册史载该项目发端于 1993 年“非官方 386BSD Patchkit”，原目标是产出 386BSD 的中间快照以解决 patchkit 无法解决的问题，并记 386BSD 当时已被冷落近一年；NetBSD 0.8 安装说明（1993-04-19）记其源码取自 386BSD 0.1 并打上 0.2.2 patchkit。早期移植者以 386BSD 为基线再改，依赖关系决定起点工作量分布。引文出处：Hubbard J. FreeBSD Handbook: History[EB/OL]. FreeBSD Documentation Archive；Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19. https://www.krsaborio.net/unix-source-code/research/1993/0419.html；引文按 L3 纪律：以上为公开文献记载（官方手册与同时代公告），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.1.6\tcorpus_gap\t1579;{rid}\t{cid}\tofficial_doc\tprimary\tD1\t008-9-fill-b004\tsupplemented\t"
                 "FreeBSD 手册史（库内全文 ref1579）＋NetBSD 0.8 安装说明；基线依赖与起点工作量分布\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.1.6":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref1579#19"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
