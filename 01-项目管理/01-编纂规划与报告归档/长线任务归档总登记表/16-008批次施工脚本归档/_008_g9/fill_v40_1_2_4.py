# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.2.4（分叉争论中的技术论据）登记＋落块＋收口。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.2-386BSD 发布后的维护危机与社区分裂", "1.2.4-分叉争论中的技术论据.md")

Q1 = "NetBSD is currently 386BSD 0.1, with lots of patches applied. As such, it is completely binary-compatible with 386BSD 0.1, and is much more stable."
Q2 = "386bsd is not binary compatible with anything but the other free BSD systems (NetBSD, FreeBSD, and their kith)."

CLAIM_TEXT = ("分叉争论的技术论据以二进制兼容与稳定性为核心：NetBSD 0.8 说明（1993-04-19）称其是打了大量补丁的 386BSD 0.1、"
              "完全二进制兼容且更稳定；386bsd FAQ（1993-12-27）则记 386bsd 只与其他自由 BSD 系统二进制兼容。"
              "技术论据与邮件存档同为一手材料。")


def main():
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev = [("11508", "ref11508#web", Q1, "en", "1993-04-19", 0.95),
              ("11496", "ref11496#web", Q2, "en", "1993-12-27", 0.85)]
        ev_ids = []
        for i, (r, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{r}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 1, src
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            con.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                        [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '两处同时代说明相互对照', 'supported', '008-9', ?, ?)",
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
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b008）

NetBSD 0.8 说明（1993-04-19）称其是打了大量补丁的 386BSD 0.1、完全二进制兼容且更稳定；386bsd FAQ（1993-12-27）记 386bsd 只与其他自由 BSD 系统二进制兼容。技术论据围绕兼容与稳定性展开，与邮件存档同为一手材料。引文出处：Demetriou C G. So you say you want an interim release of 386bsd?[EB/OL]. 1993-04-19. https://www.krsaborio.net/unix-source-code/research/1993/0419.html；Burgess D. comp.os.386bsd FAQ (Part 1 of 10)[EB/OL]. 1993-12-27. https://minnie.tuhs.org/94Web/BSD-info/FAQs/genfaq0.txt；引文按 L3 纪律：以上为公开文献记载（同时代说明与 FAQ），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.2.4\tcorpus_gap\t11508;11496\t{cid}\tofficial_doc\tprimary\tD2\t008-9-fill-b008\tsupplemented\t"
                 "NetBSD 0.8 说明（ref11508）＋386bsd FAQ（ref11496）；技术论据：兼容与稳定性\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.2.4":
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
