# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.5.6（首发日期的史料比对）登记＋落块＋收口（D1 型，ref1890＋ref1586）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.5-NetBSD 1.0：首个正式发行版（1994）", "1.5.6-首发日期的史料比对.md")
EV = [
    dict(ref="1890", anchor="ref1890#3", quote="NetBSD 1.0 October 26, 1994", edate="1994-10-26", prec="day"),
    dict(ref="1586", anchor="ref1586#120", quote="NetBSD 1.0 (26 Oct 1994)", edate="1994-10-26", prec="day"),
]
CLAIM_TEXT = ("NetBSD 1.0 的首发日期在官方发行表与官方史页中均记为 1994-10-26（October 26, 1994／26 Oct 1994），两源一致。")
BATCH = "008-9-fill-b022"
BLOCK_ANCHOR = "ref1890#3"


def main():
    h = duckdb.connect(HC)
    try:
        for e in EV:
            assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{e['ref']}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-500211":
            print("WARN 水位推进：锁内号 500211，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        ev_ids = []
        for i, e in enumerate(EV):
            eid = f"EV-SUP-{evmax+1+i:06d}"
            assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, ?, 0.85, '008-9', ?, ?)",
                      [eid, f"SRC-ref:{e['ref']}", e["anchor"], e["quote"], e["edate"], e["prec"], NOW, NOW])
            ev_ids.append(eid)
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L4', '项目官方页两源互证', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        for eid in ev_ids:
            h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, ev_ids)
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: {BLOCK_ANCHOR} -->
**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-13 008-9 补证批 b022）

NetBSD 1.0 首发日期在官方发行表与官方史页中均记为 1994 年 10 月 26 日（October 26, 1994／26 Oct 1994），两源一致。引文出处：NetBSD Project. NetBSD Formal Releases[EB/OL]. https://www.netbsd.org/releases/formal.html；NetBSD Project. NetBSD history[EB/OL]. 2015. https://www.netbsd.org/about/history.html；访问日 2026-12-13；引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.5.6\tcorpus_gap\t1890;1586\t{cid}\tacademic_work\tprimary\tD1\t{BATCH}\tsupplemented\t"
                 "NetBSD 官方发行表（ref1890）＋官方史页（ref1586）；1.0 首发日期两源一致\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.5.6":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = f"DOC_MINE:{BLOCK_ANCHOR}"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
