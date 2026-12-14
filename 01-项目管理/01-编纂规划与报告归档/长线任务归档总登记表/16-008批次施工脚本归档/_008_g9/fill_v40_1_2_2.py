# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.2.2（维护者与使用者的信任断裂）登记＋落块＋收口。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.2-386BSD 发布后的维护危机与社区分裂", "1.2.2-维护者与使用者的信任断裂.md")

Q1 = "Those plans came to a rude halt when Bill Jolitz suddenly decided to withdraw his sanction from the project without any clear indication of what would be"
Q2 = "NetBSD is a new system, based heavily on 386BSD 0.1, with many improvements over 386BSD 0.1, and with different goals than those which are espoused by the principal developers of 386BSD."
Q3 = "an escape from the political wars surrounding what we consider a wonderful operating system"

CLAIM_TEXT = ("使用者对补丁进度的失望转向自带分支：FreeBSD 手册史记 Jolitz 突然撤回对中间快照项目的认可、计划戛然而止；"
              "NetBSD 0.8 安装说明记其目标与 386BSD 主要开发者不同，并称新项目是摆脱围绕 386BSD 的政治争斗。"
              "信任断裂早于组织分裂。")


def main():
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [("1579", "ref1579#21", Q1, "en", "2003", 0.9),
              ("11508", "ref11508#web", Q2, "en", "1993-04-19", 0.95),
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
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '手册史与项目自述相互印证', 'supported', '008-9', ?, ?)",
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

    BLOCK = f"""<!-- DOC_MINE: ref11508#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b006）

NetBSD 0.8 安装说明（1993-04-19）记其基于 386BSD 0.1 并作诸多改进，且目标与 386BSD 主要开发者不同，称新项目是摆脱围绕 386BSD 的政治争斗；FreeBSD 手册史记 Jolitz 突然撤回对中间快照项目的认可，计划戛然而止。信任断裂早于组织分裂。引文出处：Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19. https://www.krsaborio.net/unix-source-code/research/1993/0419.html；Hubbard J. FreeBSD Handbook: History[EB/OL]. FreeBSD Documentation Archive；引文按 L3 纪律：以上为公开文献记载（同时代公告与官方手册），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.2.2\tcorpus_gap\t11508;1579\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b006\tsupplemented\t"
                 "NetBSD 0.8 说明（ref11508）＋FreeBSD 手册史（ref1579）；信任断裂先于组织分裂\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.2.2":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref11508#web"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
