# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.4.5（发行公告的措辞变化）登记＋落块＋收口（D2 型，ref11096 条目块）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.4-NetBSD 0.8–0.9：从实验系统到独立项目", "1.4.5-发行公告的措辞变化.md")
REF = "11096"
ANCHOR = f"ref{REF}#url"
FACT = ("NetBSD 0.8 的官方发行文书为《INSTALLATION NOTES for NetBSD 0.8》，以 base08、comp08、ksrc08、src08 等发行套件组织，"
        "套件文件按 set_name.nnn 命名，原件存于 ftp.netbsd.org 官方存档。")
CLAIM_TEXT = FACT
BATCH = "008-9-fill-b021"


def main():
    h = duckdb.connect(HC)
    try:
        assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{REF}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-500191":
            print("WARN 水位推进：锁内号 500191，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        eid = f"EV-SUP-{evmax+1:06d}"
        assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
        h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, fact_text, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, NULL, ?, NULL, 'fact', '1993-04-20', 'day', 0.8, '008-9', ?, ?)",
                  [eid, f"SRC-ref:{REF}", ANCHOR, FACT, NOW, NOW])
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L2', '官方发行文书（条目级）', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, [eid])
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: {ANCHOR} -->
**新闻报道**（证据等级：L2，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-13 008-9 补证批 b021）

NetBSD 0.8 的官方发行文书为安装说明，按 base08、comp08、ksrc08、src08 等套件发行，套件文件以 set_name.nnn 命名，原件存于 ftp.netbsd.org 存档。引文出处：NetBSD Project. INSTALLATION NOTES for NetBSD 0.8[EB/OL]. 1993. https://ftp.netbsd.org/pub/NetBSD/misc/release/NetBSD/NetBSD-0.8；访问日 2026-12-13；引文按 L2 纪律：以上为背景性材料或学术二手，应与一手交叉验证，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.4.5\tcorpus_gap\t{REF}\t{cid}\tnews\tprimary\tD2\t{BATCH}\tsupplemented\t"
                 "NetBSD 0.8 官方发行文书（ref11096 条目；正文未入 fulltext）；套件化发行结构\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.4.5":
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
