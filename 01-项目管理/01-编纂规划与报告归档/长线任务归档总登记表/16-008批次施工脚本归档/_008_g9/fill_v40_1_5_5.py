# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.5.5（正式版的许可条款）登记＋落块＋收口（D1 型，ref1575）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.5-NetBSD 1.0：首个正式发行版（1994）", "1.5.5-正式版的许可条款.md")
REF = "1575"
BLOCK_NO = "470"
ANCHOR = f"ref{REF}#{BLOCK_NO}"
QUOTE = ("The newly blessed release was called 4.4BSD-Lite and was released in June 1994 under terms identical to those used for the Networking releases. "
         "Specifically, the terms allow free redistribution in source and binary form subject only to the constraint that the University copyrights remain intact and that the University receive credit when others use the code.")
EDATE = "1994-06"
CLAIM_TEXT = ("4.4BSD-Lite 于 1994 年 6 月以网络发行的相同条款发布：允许源码与二进制形式的自由再分发，"
              "只要求保留加州大学版权声明并在使用时代码致谢；完整系统另作 4.4BSD-Encumbered 发行，仍须 USL 源码许可。")
BATCH = "008-9-fill-b024"


def main():
    h = duckdb.connect(HC)
    try:
        assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{REF}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-500318":
            print("WARN 水位推进：锁内号 500318，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        eid = f"EV-SUP-{evmax+1:06d}"
        assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
        h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, 'month', 0.85, '008-9', ?, ?)",
                  [eid, f"SRC-ref:{REF}", ANCHOR, QUOTE, EDATE, NOW, NOW])
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L4', '当事人一手记载（CSRG 成员）', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        h.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)", [cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, [eid])
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: {ANCHOR} -->
**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-13 008-9 补证批 b024）

4.4BSD-Lite（1994 年 6 月）沿用网络发行条款：允许源码与二进制自由再分发，只要求保留加州大学版权声明并致谢；完整系统另作 4.4BSD-Encumbered 发行，仍须 USL 源码许可。引文出处：McKusick M K. Twenty Years of Berkeley Unix: From AT&T-Owned to Freely Redistributable[EB/OL]. 1999. https://www.oreilly.com/catalog/opensources/book/kirkmck.html；访问日 2026-12-13；引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.5.5\tcorpus_gap\t{REF}\t{cid}\tacademic_work\tprimary\tD1\t{BATCH}\tsupplemented\t"
                 "McKusick《Twenty Years of Berkeley Unix》（ref1575 block 470）；Lite 许可条款与 Encumbered 对照\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.5.5":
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
