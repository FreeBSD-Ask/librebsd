# -*- coding: utf-8 -*-
"""008-9 T305—T308：V40.1.3.3（早期提交权限的分配）登记＋落块＋收口（D1 型，复用 ref2788）。"""
import csv
import datetime
import os
import duckdb

ROOT = r"D:\librebsd"
HC = "04-现代研究文献/historical_claims.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.3-NetBSD 创建者与早期核心成员", "1.3.3-早期提交权限的分配.md")
REF = "2788"
ANCHOR = "url:www.theos.com/deraadt/coremail.html"
EV = [
    dict(block="47", quote="The majority of people who contribute have no source tree access, and submit software or diffs to people who do.",
         edate="1995-06-21"),
    dict(block="22", quote="Everybody who's got source tree access is, de facto, a representative of the project in at least some minor way.",
         edate="1995-04-27"),
]
CLAIM_TEXT = ("NetBSD 早期源码树写权限集中于少数人：cgd 1995 年 4 月在 CVS access 讨论中指出，有源码树权限者在事实上是项目的代表；"
              "同年 6 月又指出多数贡献者没有源码树权限，只能把软件或 diff 提交给有权限者。")
BATCH = "008-9-fill-b013"
BLOCK_ANCHOR = f"ref{REF}#47"


def main():
    h = duckdb.connect(HC)
    try:
        assert h.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [f"SRC-ref:{REF}"]).fetchone()[0] == 1
        h.execute("BEGIN TRANSACTION")
        mx = int(h.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert h.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        if cid != "CL-RM-499982":
            print("WARN 水位推进：锁内号 499982，实取", cid)
        evmax = int(h.execute("SELECT max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0])
        ev_ids = []
        for i, e in enumerate(EV):
            eid = f"EV-SUP-{evmax+1+i:06d}"
            assert h.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [eid]).fetchone()[0] == 0
            h.execute("INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, event_date_precision, confidence, extracted_by, created_at, updated_at) VALUES (?, ?, ?, ?, 'en', 'quote', ?, 'day', 0.85, '008-9', ?, ?)",
                      [eid, f"SRC-ref:{REF}", f"{ANCHOR}#{e['block']}", e["quote"], e["edate"], NOW, NOW])
            ev_ids.append(eid)
        h.execute("INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) VALUES (?, ?, 'L4', '当事人一手记载（core 通信自存档）', 'supported', '008-9', ?, ?)",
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
**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-11 008-9 补证批 b013）

1995 年 cgd 在 NetBSD core 通信中论 CVS 权限：有源码树权限者在事实上是项目的代表；多数贡献者没有源码树权限，只能把软件或 diff 提交给有权限者。引文出处：de Raadt T. NetBSD core 邮件存档（core mail archive）[EB/OL]. 1994. https://www.theos.com/deraadt/coremail.html；引文按 L4 纪律：以上为当事人一手记载，属过程性证据，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"V40.1.3.3\tcorpus_gap\t{REF}\t{cid}\tacademic_work\tprimary\tD1\t{BATCH}\tsupplemented\t"
                 "de Raadt 自存档 NetBSD core 通信（ref2788）；CVS 权限分配与多数贡献者无权限\n")
    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.3.3":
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
