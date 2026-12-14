# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.1.5（1.0 与 0.1 发行间隔）登记＋落块＋收口。"""
import csv
import datetime
import os
import re
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.1-386BSD 的历史背景与技术遗产", "1.1.5-386BSD 1.0 的发行时点.md")

CLAIM_TEXT = ("386BSD 1.0 的发行信自述其 1994 年 10 月的发行是对 1992 年 0.1 的更新；0.1 公告记为 1992 年 7 月 14 日。"
              "两版相隔约两年三个月，发行信并称 1.0 为首个正式发行：此前的进行中版本存在无法及时解决的重大问题而须重新设计，"
              "故以实验性测试版形式提供。")


def norm(t):
    return re.sub(r"\s+", " ", t).strip()


def main():
    ft = duckdb.connect(FT, read_only=True)
    blocks = dict(ft.execute("SELECT block_index, block_content FROM fulltext_blocks WHERE reference_id='10944'").fetchall())
    ft.close()
    q1 = norm(blocks["3"])
    q1 = "We are pleased to present the October 1994 386BSD Release 1.0 update to our earlier 1992 386BSD Release 0.1."
    assert q1 in norm(blocks["3"]), norm(blocks["3"])[:200]
    q2 = "Release 1.0 is the first official release of 386BSD. Earlier work-in-progress versions of 386BSD had significant problems that could not be addressed in a timely fashion without redesign."
    assert q2 in norm(blocks["49"]), norm(blocks["49"])[:300]
    q3 = "14 July 1992"
    ev = [
        ("10944", "ref10944#3", q1, "en", "1994-10", 0.95),
        ("10944", "ref10944#49", q2, "en", "1994-10", 0.95),
        ("11494", "ref11494#web", q3, "en", "1992-07-14", 0.9),
    ]
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev_ids = []
        for i, (rid, anchor, quote, lang, edate, conf) in enumerate(ev):
            src = f"SRC-ref:{rid}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 1, src
            eid = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            con.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                        [eid, src, anchor, quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(eid)
        con.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L3', '发行信自述与公告日期互证', 'supported', '008-9', ?, ?)",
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

    BLOCK = f"""<!-- DOC_MINE: ref10944#3 -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 008-9 补证批 b003）

386BSD 1.0 发行信（1994 年 9 月 1 日）自述其 1994 年 10 月的发行是对 1992 年 0.1 的更新，并称 1.0 为首个正式发行：此前的进行中版本存在无法及时解决的重大问题而须重新设计，故以实验性测试版提供。0.1 公告记为 1992 年 7 月 14 日，两版相隔约两年三个月。引文出处：Jolitz W F. 386BSD Release 1.0 Release Letter[EB/OL]. 1994-09-01. 引文按 L3 纪律：以上为公开文献记载（官方发行信），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.1.5\tcorpus_gap\t10944;11494\t{cid}\tofficial_doc\tprimary\tD1\t008-9-fill-b003\tsupplemented\t"
                 "386BSD 1.0 发行信（库内全文 ref10944）＋0.1 公告（ref11494）；两来源互证发行间隔与维护节奏\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.1.5":
            assert r["status"] == "open"
            r["status"] = "supplemented"; r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref10944#3"; r["resolution_claim_id"] = cid
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print("supplement+exceptions updated", cid)


if __name__ == "__main__":
    main()
