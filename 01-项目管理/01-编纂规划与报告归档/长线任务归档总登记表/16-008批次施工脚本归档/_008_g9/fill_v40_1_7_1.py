# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.7.1（技术方向争论的三个焦点）登记＋落块＋收口（D1 型，ref2788）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.7-早期争议：技术方向与组织方式的分歧", "1.7.1-技术方向争论的三个焦点.md")
REF = "2788"
BLOCK_NO = "47"
ANCHOR = f"url:www.theos.com/deraadt/coremail.html#{BLOCK_NO}"
QUOTE = "You'll notice that there're relatively few cases of \"person did X, it was then backed out by person Y because it was broken\" (and most of the instances of that you see are because it was only half done)."
EDATE = None
CLAIM_TEXT = ("NetBSD core 通信记代码质量争议：cgd 称代码被他人以损坏为由撤销的情形相对少见，多数此类实例只因改动只做了一半。")
BATCH = "008-9-fill-b026"
BLOCK_ANCHOR = f"ref{REF}#{BLOCK_NO}"


def main():
    h = duckdb.connect(HC)
    try:
        assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{REF}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-500418":
            print("WARN 水位推进：锁内号 500418，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        eid = f"EV-SUP-{evmax+1:06d}"
        assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
        h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, NULL, 0.85, '008-9', ?, ?)",
                  [eid, f"SRC-ref:{REF}", ANCHOR, QUOTE, EDATE, NOW, NOW])
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L4', '当事人一手记载（core 通信自存档）', 'supported', '008-9', ?, ?)",
                  [cid, CLAIM_TEXT, NOW, NOW])
        link_id = int(h.execute("SELECT max(id) FROM claim_evidence").fetchone()[0]) + 1
        assert h.execute("SELECT count(*) FROM claim_evidence WHERE id=?", [link_id]).fetchone()[0] == 0
        h.execute("INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?, ?, ?, 'primary', ?)", [link_id, cid, eid, NOW])
        h.execute("COMMIT")
        print("WROTE", cid, [eid])
    except Exception:
        h.execute("ROLLBACK"); raise
    finally:
        h.close()

    BLOCK = f"""<!-- DOC_MINE: {BLOCK_ANCHOR} -->
**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-13 008-9 补证批 b026）

NetBSD core 通信记代码质量争议：cgd 称某人做 X 又被他人以损坏为由撤销的情形相对少见，多数实例只因改动半途；技术方向之争由此可由邮件串复原。引文出处：de Raadt T. NetBSD core 邮件存档（core mail archive）[EB/OL]. 1994. https://www.theos.com/deraadt/coremail.html；引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.7.1\tcorpus_gap\t{REF}\t{cid}\tacademic_work\tprimary\tD1\t{BATCH}\tsupplemented\t"
                 "de Raadt 自存档 core 通信（ref2788 block 47）；代码质量争议与撤销惯例\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.7.1":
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
