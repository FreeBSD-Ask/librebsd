# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.3.2（核心团队的准入惯例）登记＋落块＋收口。"""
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
                 "1.3-NetBSD 创建者与早期核心成员", "1.3.2-核心团队的准入惯例.md")

NEWREFS = [
    dict(url="http://mail-index.netbsd.org/current-users/1994/12/05/0030.html", title="current-users: Re: Contributions（cgd 论 core 扩容）",
         author="Demetriou C G", year=1994, org="The NetBSD Project",
         entry="Demetriou C G. Re: Contributions[EB/OL]. current-users mailing list, 1994-12-05.",
         stype="mailing_list", carrier="email", layer=2, fh=True, cont=True, sdate="1994", anchor="b1"),
    dict(url="https://mail-index.netbsd.org/netbsd-users/1994/12/23/0000.html", title="netbsd-users: Theo De Raadt（core 要求辞职公告）",
         author="Glass A", year=1994, org="The NetBSD Project",
         entry="Glass A. Theo De Raadt[EB/OL]. netbsd-users mailing list, 1994-12-23.",
         stype="mailing_list", carrier="email", layer=2, fh=True, cont=True, sdate="1994", anchor="b2"),
    dict(url="https://mail-index.netbsd.org/netbsd-announce/1995/08/24/0000.html", title="netbsd-announce: Chris Demetriou has resigned from the NetBSD core group.",
         author="Conklin J T", year=1995, org="The NetBSD Project",
         entry="Conklin J T. Chris Demetriou has resigned from the NetBSD core group[EB/OL]. netbsd-announce, 1995-08-24.",
         stype="mailing_list", carrier="email", layer=2, fh=True, cont=True, sdate="1995", anchor="b3"),
]

Q = [
    "Invariably, it's been \"shot down\" by one or another of the members of 'core'.",
    "I, for one, do not feel that we should do this without a unanimous decision by the people already in 'core'.",
    "On December 20, Theo de Raadt was asked to resign from the NetBSD Project by the remaining members of 'core'.",
    "Chris was a cofounder of the NetBSD Project, which had its first public release in April 1993.",
]
CLAIM_TEXT = ("核心团队准入以内部共识为惯例：1994 年 cgd 记扩容建议数次被 core 成员否决，并主张须 core 全体一致；"
              "Adam Glass 1994-12-23 公告 Theo de Raadt 因长期粗暴行为被 core 要求辞职；1995 年公告称 Chris Demetriou 为共同创始人。")


def main():
    ft = duckdb.connect(FT)
    rids = []
    try:
        ft.execute("BEGIN TRANSACTION")
        for r in NEWREFS:
            hit = ft.execute("SELECT id FROM reference WHERE source_url=?", [r["url"]]).fetchall()
            if hit:
                rids.append(hit[0][0]); continue
            mx = int(ft.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0])
            rid = str(mx + 1)
            ft.execute("INSERT INTO reference (id, format, title, author, year, source_url, bibliography_entry, download_date, ocr_status, status, created_at, updated_at, year_raw, extraction_status) VALUES (?, 'web', ?, ?, ?, ?, ?, ?, 'ocr_pending', 'kaoju_new', ?, ?, ?, 'extracted')",
                       [rid, r["title"], r["author"], r["year"], r["url"], r["entry"], TODAY, NOW, NOW, str(r["year"])])
            rids.append(rid)
        ft.execute("COMMIT")
    except Exception:
        ft.execute("ROLLBACK"); raise
    finally:
        ft.close()
    print("ref ids", rids)

    h = duckdb.connect(HC)
    try:
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev_ids = []
        for i, (r, meta, quote, edate) in enumerate(zip(rids, NEWREFS, Q[:3], ["1994-12-05", "1994-12-23", "1995-08-24"])):
            src = f"SRC-ref:{r}"
            if h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 0:
                h.execute("INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, carrier, source_layer, source_date, date_precision, author, organization, first_hand, contemporary, provenance_url, acquired_at, created_at, updated_at) VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                          [src, r, meta["title"], meta["stype"], meta["carrier"], meta["layer"], meta["sdate"], meta["author"], meta["org"], meta["fh"], meta["cont"], meta["url"], NOW, NOW, NOW])
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, 0.85, '008-9', ?, ?)",
                      [eid, src, f"ref{r}#{meta['anchor']}", quote, edate, NOW, NOW])
            ev_ids.append(eid)
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '项目邮件列表一手公告', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        for eid in ev_ids:
            h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, ev_ids)
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: ref{rids[1]}#b2 -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b012）

1994 年 cgd 在 current-users 记 core 扩容建议数次被 core 成员否决，并主张须 core 全体一致方可扩员；Adam Glass 1994-12-23 公告 Theo de Raadt 因长期粗暴行为被 core 要求辞职；1995 年公告称 Chris Demetriou 为共同创始人、首版 1993 年 4 月。core 准入以内部共识为惯例。引文出处：Demetriou C G. Re: Contributions[EB/OL]. 1994-12-05. http://mail-index.netbsd.org/current-users/1994/12/05/0030.html；Glass A. Theo De Raadt[EB/OL]. 1994-12-23. https://mail-index.netbsd.org/netbsd-users/1994/12/23/0000.html；Conklin J T. Chris Demetriou has resigned from the NetBSD core group[EB/OL]. 1995-08-24. https://mail-index.netbsd.org/netbsd-announce/1995/08/24/0000.html；引文按 L3 纪律：以上为项目邮件列表公开记载，非经整理的直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.3.2\tcorpus_gap\t{';'.join(rids)}\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b012\tsupplemented\t"
                 "NetBSD 邮件列表三公告（cgd／Glass／Conklin）；core 准入与除名惯例\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.3.2":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = f"DOC_MINE:ref{rids[1]}#b2"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
