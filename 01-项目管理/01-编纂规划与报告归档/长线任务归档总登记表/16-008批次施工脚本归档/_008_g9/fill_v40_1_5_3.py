# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.5.3（发行文书的体例约定）登记＋落块＋收口（D1 型，ref10389）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.5-NetBSD 1.0：首个正式发行版（1994）", "1.5.3-发行文书的体例约定.md")
REF = "10389"
BLOCK_NO = "web"
ANCHOR = f"ref{REF}#{BLOCK_NO}"
QUOTE = "This update to the 4.1 distribution of June 1981 provides support for the VAX 11/730, full networking and interprocess communication support, an entirely new file system, and many other new features."
EDATE = "1983"
CLAIM_TEXT = ("伯克利发行文书沿用手册总页前言体例并逐版增补：4.2 前言自述其为 1981 年 6 月 4.1 发行的更新，"
              "列出 VAX 11/730 支持、完整网络与进程间通信、全新文件系统等新特性。")
BATCH = "008-9-fill-b023"


def main():
    h = duckdb.connect(HC)
    try:
        assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{REF}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-500275":
            print("WARN 水位推进：锁内号 500275，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        eid = f"EV-SUP-{evmax+1:06d}"
        assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
        h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, 'year', 0.85, '008-9', ?, ?)",
                  [eid, f"SRC-ref:{REF}", ANCHOR, QUOTE, EDATE, NOW, NOW])
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L4', '发行方当期自述', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, [eid])
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: {ANCHOR} -->
**官方文档**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-13 008-9 补证批 b023）

伯克利 4.2 发行前言自述为 1981 年 6 月 4.1 发行的更新，列 VAX 11/730、完整网络与进程间通信、全新文件系统等新特性；发行文书以手册总页前言逐版增补。引文出处：The Regents of the University of California. Preface to the 4.2 Berkeley distribution[Z/OL]. 1983. https://cgit.netbsd.org/src/tree/share/man/man0/title.urm；访问日 2026-12-13；引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.5.3\tcorpus_gap\t{REF}\t{cid}\tofficial_doc\tprimary\tD1\t{BATCH}\tsupplemented\t"
                 "伯克利手册总页前言（ref10389）；发行文书体例与逐版增补\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.5.3":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = f"DOC_MINE:{ANCHOR}"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
