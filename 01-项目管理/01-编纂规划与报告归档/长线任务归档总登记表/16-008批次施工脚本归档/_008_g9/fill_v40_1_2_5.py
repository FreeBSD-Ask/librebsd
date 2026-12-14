# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.2.5（邮件列表上的公开争执）登记＋落块＋收口。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.2-386BSD 发布后的维护危机与社区分裂", "1.2.5-邮件列表上的公开争执.md")

Q1 = "NetBSD is the older (or newer depending on whom you choose to believe) and FreeBSD is the other."
Q2 = "is usually looked upon as either an attempt by some folks for the net to do their homework, or as an attempt to start yet another flame-war."
Q3 = "we were in unanimous agreement that something had to be done and decided to assist Bill by providing this interim ``cleanup'' snapshot."

CLAIM_TEXT = ("公开争执以邮件与 FAQ 为载体：386bsd FAQ 记两派并立（NetBSD 与 FreeBSD，“older or newer depending on whom you choose to believe”），"
              "并把系统对比请求视为可能“发动又一场 flame-war”；FreeBSD 手册史记开发者一致认为必须行动、决定协助 Jolitz 提供中间 clean-up 快照。"
              "争执文本即本节的一手材料。")


def main():
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [("11496", "ref11496#web", Q1, "en", "1993-12-27", 0.85),
              ("11496", "ref11496#web", Q2, "en", "1993-12-27", 0.85),
              ("1579", "ref1579#21", Q3, "en", "2003", 0.9)]
        ev_ids = []
        for i, (r, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{r}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 1, src
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            con.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                        [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '同时代 FAQ 与官方手册相印证', 'supported', '008-9', ?, ?)",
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

    BLOCK = f"""<!-- DOC_MINE: ref11496#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b009）

386bsd FAQ（1993-12-27）记 NetBSD 与 FreeBSD 两派并立（“older or newer depending on whom you choose to believe”），并把系统对比请求视为可能发动又一场 flame-war；FreeBSD 手册史记开发者一致认为必须行动、决定协助 Jolitz 提供中间 clean-up 快照。争执文本即本节一手材料。引文出处：Burgess D. comp.os.386bsd FAQ (Part 1 of 10)[EB/OL]. 1993-12-27. https://minnie.tuhs.org/94Web/BSD-info/FAQs/genfaq0.txt；Hubbard J. FreeBSD Handbook: History[EB/OL]. FreeBSD Documentation Archive；引文按 L3 纪律：以上为公开文献记载（同时代 FAQ 与官方手册），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.2.5\tcorpus_gap\t11496;1579\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b009\tsupplemented\t"
                 "386bsd FAQ（ref11496）＋FreeBSD 手册史（ref1579）；公开争执文本\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.2.5":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref11496#web"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
