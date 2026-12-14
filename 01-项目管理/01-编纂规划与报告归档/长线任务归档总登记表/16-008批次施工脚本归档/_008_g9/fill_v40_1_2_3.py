# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.2.3（NetBSD 与 FreeBSD 的分流节点）登记＋落块＋收口。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.2-386BSD 发布后的维护危机与社区分裂", "1.2.3-NetBSD 与 FreeBSD 的分流节点.md")

Q1 = "13 Nov 1993 - Status on discussed merge between NetBSD and FreeBSD"
Q2 = "Some of you may remember the early working title for the project being ``386BSD 0.5'' or ``386BSD Interim''"
Q3 = "We can walk our road together if our goals are all the same; We can run alone and free if we pursue a different aim."

CLAIM_TEXT = ("分流是过程而非单点事件：1993 年 11 月 TUHS 公告索引仍有“NetBSD 与 FreeBSD 合并讨论之现状”的公开公告；"
              "FreeBSD 手册史记其早期工作名为“386BSD 0.5”或“386BSD Interim”；NetBSD 0.8 说明引“目标相同可同行、"
              "追求不同则各自走”之语。补丁路线的分道在数月间渐进完成。")


def main():
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [("11493", "ref11493#web", Q1, "en", "1993-11-13", 0.9),
              ("1579", "ref1579#20", Q2, "en", "2003", 0.9),
              ("11508", "ref11508#web", Q3, "en", "1993-04-19", 0.95)]
        ev_ids = []
        for i, (r, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{r}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 1, src
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            con.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                        [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '公告、手册史与项目自述三方互证', 'supported', '008-9', ?, ?)",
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

    BLOCK = f"""<!-- DOC_MINE: ref11493#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b007）

TUHS 1993 年公告索引列 1993-11-13“NetBSD 与 FreeBSD 合并讨论之现状”，可见两线在分道过程中仍公开讨论合并；FreeBSD 手册史记早期工作名为“386BSD 0.5／Interim”；NetBSD 0.8 说明引“目标相同可同行，追求不同则各自走”之语。分流是数月间的过程而非单点事件。引文出处：Toomey W. 1993 BSD Usenet Announcements[EB/OL]. TUHS. https://minnie.tuhs.org/BSD-info/1993-announce.html；Hubbard J. FreeBSD Handbook: History[EB/OL]. FreeBSD Documentation Archive；Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19；引文按 L3 纪律：以上为公开文献记载（公告索引、官方手册与同时代说明），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.2.3\tcorpus_gap\t11493;1579;11508\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b007\tsupplemented\t"
                 "TUHS 公告索引（ref11493）＋FreeBSD 手册史（ref1579）＋NetBSD 0.8 说明（ref11508）；分流为过程\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.2.3":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref11493#web"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
