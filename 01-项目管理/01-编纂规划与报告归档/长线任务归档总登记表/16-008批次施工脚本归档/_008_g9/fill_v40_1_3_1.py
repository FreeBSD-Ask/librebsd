# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.3.1（四位创始人的角色分工与互证）登记＋落块＋收口。"""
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
                 "1.3-NetBSD 创建者与早期核心成员", "1.3.1-四位创始人的角色分工.md")

NEWREFS = [
    dict(url="https://www.netbsd.org/about/history.html", title="The History of the NetBSD Project",
         author="The NetBSD Project", year=2026, org="The NetBSD Foundation",
         entry="The NetBSD Project. The History of the NetBSD Project[EB/OL]. https://www.netbsd.org/about/history.html.",
         stype="official_doc", carrier="web", layer=3, fh=False, cont=False, sdate="2026"),
    dict(url="https://www.tuhs.org/pipermail/tuhs/2018-March/014846.html", title="[TUHS] Happy 25th Birthday NetBSD!",
         author="Reed J C", year=2018, org="The Unix Heritage Society",
         entry="Reed J C. Happy 25th Birthday NetBSD![EB/OL]. TUHS mailing list, 2018-03-22.",
         stype="mailing_list", carrier="email", layer=2, fh=True, cont=True, sdate="2018"),
]

Q1 = "The NetBSD project was founded by Chris Demetriou, Theo de Raadt, Adam Glass and Charles M. Hannum."
Q2 = "Chris G. Demetriou <cgd@sun-lamp.cs.berkeley.edu> Adam Glass <glass@sun-lamp.cs.berkeley.edu> Theo Deraadt <deraadt@sun-lamp.cs.berkeley.edu>"
Q3 = "Theo told me (seven years ago) that he, cgd, and glass (and one other person) planned it within 30 minutes after discussing with the CSRG and BSDI guys in the hot tub"

CLAIM_TEXT = ("四位创始人的角色分工以当事人与项目文本互证：NetBSD 官网史页明列创始人为 Chris Demetriou、Theo de Raadt、"
              "Adam Glass 与 Charles M. Hannum，并记 1993 年因对野补丁质量与 386BSD 难以纳入补丁的不满而创项目；"
              "0.8 说明（1993-04-19）的“We are:”署名同列四人（另有 Sean Eric Fagan、Rodney Grimes 等）；"
              "Jeremy Reed 记 Theo 所述：cgd、glass 等人在 1993 年 1 月 USENIX 期间圣迭戈温泉浴池中半小时内定计。")


def ensure_refs():
    con = duckdb.connect(FT)
    ids = []
    try:
        con.execute("BEGIN TRANSACTION")
        for r in NEWREFS:
            hit = con.execute("SELECT id FROM reference WHERE source_url=?", [r["url"]]).fetchall()
            if hit:
                ids.append(hit[0][0]); continue
            mx = int(con.execute("SELECT max(CAST(id AS INTEGER)) FROM reference").fetchone()[0])
            rid = str(mx + 1)
            con.execute(
                "INSERT INTO reference (id, format, title, author, year, source_url, bibliography_entry, "
                "download_date, ocr_status, status, created_at, updated_at, year_raw, extraction_status) "
                "VALUES (?, 'web', ?, ?, ?, ?, ?, ?, 'ocr_pending', 'kaoju_new', ?, ?, ?, 'extracted')",
                [rid, r["title"], r["author"], r["year"], r["url"], r["entry"], TODAY, NOW, NOW, str(r["year"])])
            ids.append(rid)
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK"); raise
    finally:
        con.close()
    return ids


def main():
    nids = ensure_refs()
    print("new refs", dict(zip([r["url"] for r in NEWREFS], nids)))
    h = duckdb.connect(HC)
    try:
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [(nids[0], "ref" + nids[0] + "#web", Q1, "en", "2026", 0.8),
              ("11508", "ref11508#web", Q2, "en", "1993-04-19", 0.95),
              (nids[1], "ref" + nids[1] + "#web", Q3, "en", "2018-03-22", 0.7)]
        ev_ids = []
        for i, (r, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{r}"
            n_raw = h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0]
            if n_raw == 0:
                meta = next(m for m in NEWREFS if r in nids and m["url"] and nids.index(r) == NEWREFS.index(m))
                h.execute(
                    "INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, carrier, "
                    "source_layer, source_date, date_precision, author, organization, first_hand, contemporary, "
                    "provenance_url, acquired_at, created_at, updated_at) "
                    "VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                    [src, r, meta["title"], meta["stype"], meta["carrier"], meta["layer"], meta["sdate"],
                     meta["author"], meta["org"], meta["fh"], meta["cont"], meta["url"], NOW, NOW, NOW])
            assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 1, src
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                      [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '官网史页、同时代说明与当事人回忆互证', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        for eid in ev_ids:
            h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, ev_ids)
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: ref{nids[0]}#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b011）

NetBSD 官网史页明列创始人为 Chris Demetriou、Theo de Raadt、Adam Glass 与 Charles M. Hannum，并记 1993 年因补丁质量与 386BSD 难以纳补丁而创项目；0.8 说明的“We are:”署名同列四人；Jeremy Reed 记 Theo 所述：cgd、glass 等在 1993 年 1 月 USENIX 期间圣迭戈温泉浴池中半小时内定计。引文出处：The NetBSD Project. The History of the NetBSD Project[EB/OL]. https://www.netbsd.org/about/history.html；Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19；Reed J C. Happy 25th Birthday NetBSD![EB/OL]. TUHS, 2018-03-22. https://www.tuhs.org/pipermail/tuhs/2018-March/014846.html；引文按 L3 纪律：以上为公开文献记载（官网史页、同时代说明与当事人回忆），非全为当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.3.1\tcorpus_gap\t{nids[0]};11508;{nids[1]}\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b011\tsupplemented\t"
                 "NetBSD 官网史页＋0.8 说明＋TUHS 帖；四位创始人之互证\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.3.1":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = f"DOC_MINE:ref{nids[0]}#web"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
