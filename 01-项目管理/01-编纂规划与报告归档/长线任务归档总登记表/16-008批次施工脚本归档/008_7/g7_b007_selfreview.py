# -*- coding: utf-8 -*-
"""008-7 · g7-b007 组内自我复核四判据（FR-024）：
覆盖（coverage）／一致（consistency）／可复算（recomputability）／留痕（traceability）。
只读组库与主库、ties 到批次 TSV；缺省打印，`--report PATH` 落 Markdown。
"""
import argparse
import csv
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[2]
GDB = ROOT / "04-现代研究文献" / "historical_claims_audit_g7.duckdb"
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
DOUBTS = ROOT / "04-现代研究文献" / "06-存疑数据库" / "doubts_standalone.duckdb"
TDESIGN = ROOT / "05-卷册大纲" / "映射" / "title-design" / "V07.tsv"
DG7 = (3, 7, 23, 38, 41, 60, 62)

findings = []
def chk(name, ok, detail=""):
    findings.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    g = duckdb.connect(str(GDB), read_only=True)
    g.execute(f"ATTACH '{AUDIT.as_posix()}' AS au (READ_ONLY)")
    g.execute(f"ATTACH '{DOUBTS.as_posix()}' AS db (READ_ONLY)")

    # ---------- 覆盖 ----------
    n_slot = g.execute("SELECT count(*) FROM slot_assignment_g7").fetchone()[0]
    d_slot = g.execute("SELECT count(DISTINCT claim_id) FROM slot_assignment_g7").fetchone()[0]
    chk("覆盖·slot 行数=1288 且 claim 唯一", n_slot == 1288 and d_slot == 1288, f"rows={n_slot} distinct={d_slot}")

    n_rec = g.execute("SELECT count(*) FROM source_reconciliation_g7").fetchone()[0]
    d_rec = g.execute("SELECT count(DISTINCT (claim_id,evidence_id)) FROM source_reconciliation_g7").fetchone()[0]
    chk("覆盖·recon 主键唯一（无重复键）", n_rec == d_rec, f"rows={n_rec} distinct_keys={d_rec}")

    n_dr = g.execute("SELECT count(*) FROM doubt_review_008_g7").fetchone()[0]
    d_dr = g.execute("SELECT count(DISTINCT doubt_id) FROM doubt_review_008_g7").fetchone()[0]
    chk("覆盖·doubt_review 103 且 doubt 唯一", n_dr == 103 and d_dr == 103, f"rows={n_dr} distinct={d_dr}")

    # title_candidate: 每 target_uid 恰 5 候选、恰 1 选中
    tc = g.execute("SELECT target_uid, count(*), sum(CASE WHEN selected THEN 1 ELSE 0 END) FROM title_candidate GROUP BY 1").fetchall()
    bad_tc = [t for t in tc if t[1] != 5 or t[2] != 1]
    chk("覆盖·title_candidate 20 题×5 候选、各 1 选中", len(tc) == 20 and not bad_tc, f"targets={len(tc)} bad={len(bad_tc)}")

    # ---------- 一致 ----------
    # Q20 由六维复算（slot_assignment_g7 无 q20 列，按 5T+5E+3A+3F+2P+2L 现算）
    q_expr = "(5*t+5*e+3*a+3*f+2*p+2*l)"
    # QUALIFIED 阈值成立：q20>=80 ∧ T/E/A/F/P>=4 ∧ L=5
    q_real = g.execute(
        f"""SELECT count(*) FROM slot_assignment_g7 WHERE verdict='QUALIFIED'
           AND NOT ({q_expr}>=80 AND t>=4 AND e>=4 AND a>=4 AND f>=4 AND p>=4 AND l=5)"""
    ).fetchone()[0]
    chk("一致·QUALIFIED 阈值成立（Q20>=80∧T/E/A/F/P>=4∧L=5）", q_real == 0, f"violation={q_real}")

    # 非 QUALIFIED 不得满足全部阈值（否则应为 QUALIFIED）
    q_low = g.execute(
        f"""SELECT count(*) FROM slot_assignment_g7 WHERE verdict<>'QUALIFIED'
           AND ({q_expr}>=80 AND t>=4 AND e>=4 AND a>=4 AND f>=4 AND p>=4 AND l=5)"""
    ).fetchone()[0]
    chk("一致·达标行必判 QUALIFIED（无漏判）", q_low == 0, f"unpromoted={q_low}")

    # NEEDS_COMPLETION 行须有理由码（补五字段/拆节/补溯源等）
    nc_noreason = g.execute("SELECT count(*) FROM slot_assignment_g7 WHERE verdict='NEEDS_COMPLETION' AND (reason_code IS NULL OR reason_code='')").fetchone()[0]
    chk("一致·NEEDS_COMPLETION 均有理由码", nc_noreason == 0, f"missing={nc_noreason}")

    # 多维分值域 1..5
    rng = g.execute(
        "SELECT count(*) FROM slot_assignment_g7 WHERE t<1 OR t>5 OR e<1 OR e>5 OR a<1 OR a>5 OR f<1 OR f>5 OR p<1 OR p>5 OR l<1 OR l>5"
    ).fetchone()[0]
    chk("一致·六维分值域 1—5", rng == 0, f"out_of_range={rng}")

    # recon diff_class 不得为 MATCH（契约：一致行只计数不入表）
    bad_dc = g.execute("SELECT count(*) FROM source_reconciliation_g7 WHERE diff_class='MATCH'").fetchone()[0]
    chk("一致·recon 无 MATCH 行（一致只计数）", bad_dc == 0, f"match_rows={bad_dc}")
    allowed = "LOCATOR_GAP|QUOTE_ANOMALY|MISSING|HASH_MISMATCH|VERSION_DRIFT"
    bad_dc2 = g.execute(f"SELECT count(*) FROM source_reconciliation_g7 WHERE diff_class NOT IN ('{allowed.replace('|','\',\'')}')").fetchone()[0]
    chk("一致·recon diff_class 属契约枚举", bad_dc2 == 0, f"unknown={bad_dc2}")

    # ---------- 可复算 ----------
    dist = dict(g.execute("SELECT verdict, count(*) FROM slot_assignment_g7 GROUP BY 1").fetchall())
    exp_dist = {"NEEDS_COMPLETION": 940, "NEEDS_EVIDENCE": 27, "UNDECIDED": 320, "QUALIFIED": 1, "REJECTED": 0}
    ok_dist = all(dist.get(k, 0) == v for k, v in exp_dist.items()) and sum(dist.values()) == 1288
    chk("可复算·五态分布 = 报告（940/27/320/1/0）", ok_dist, str(dist))

    # 分卷复算（target_uid 卷级 V-0NN 或 SS- → 经 target_set 归卷）
    per_vol = {}
    rows = g.execute(
        """SELECT s.target_uid, ts.path FROM slot_assignment_g7 s
           LEFT JOIN au.target_set ts ON ts.target_uid = s.target_uid"""
    ).fetchall()
    from collections import Counter
    vols = Counter()
    no_ts = 0
    for uid, path in rows:
        if path:
            p = path.split("/")
            v = int(p[1].split("卷")[0].replace("第", ""))
            vols[v] += 1
        else:
            no_ts += 1
    exp_vol = {3: 175, 7: 3, 23: 79, 38: 52, 41: 148, 60: 502, 62: 329}
    ok_vol = all(vols.get(k, 0) == v for k, v in exp_vol.items()) and no_ts == 0
    chk("可复算·分卷分布 = 报告", ok_vol, f"{dict(vols)} no_target_set={no_ts}")

    # ---------- 留痕·可追溯 ----------
    # slot_assignment.target_uid 必在 target_set
    orph_slot = g.execute(
        "SELECT count(*) FROM slot_assignment_g7 s LEFT JOIN au.target_set ts ON ts.target_uid=s.target_uid WHERE ts.target_uid IS NULL"
    ).fetchone()[0]
    chk("留痕·slot 全部 target_uid 可解析", orph_slot == 0, f"orphan={orph_slot}")

    orph_tc = g.execute(
        "SELECT count(*) FROM title_candidate c LEFT JOIN au.target_set ts ON ts.target_uid=c.target_uid WHERE ts.target_uid IS NULL"
    ).fetchone()[0]
    chk("留痕·title_candidate 全部 target_uid 可解析", orph_tc == 0, f"orphan={orph_tc}")

    orph_dr = g.execute(
        "SELECT count(*) FROM doubt_review_008_g7 d LEFT JOIN db.doubts_to_resolve b ON b.id=d.doubt_id WHERE b.id IS NULL"
    ).fetchone()[0]
    chk("留痕·doubt_review 全部 doubt_id 可解析", orph_dr == 0, f"orphan={orph_dr}")

    # title_candidate 仅 V07 第 10 章子节（target_set.path 为数字路径 /7/10/S/SS）
    tch = g.execute(
        "SELECT count(*) FROM title_candidate c JOIN au.target_set ts ON ts.target_uid=c.target_uid WHERE ts.path NOT LIKE '/7/10/%'"
    ).fetchone()[0]
    chk("留痕·title_candidate 全部落 V07 第 10 章", tch == 0, f"off_chapter={tch}")

    # 落账题与 title-design 一致（selected 题 = V07.tsv 现行题）
    sel = g.execute("SELECT target_uid, title FROM title_candidate WHERE selected").fetchall()
    ts = {r[0]: r[1] for r in g.execute("SELECT target_uid, title FROM au.target_set").fetchall()}
    design = {}
    if TDESIGN.exists():
        with TDESIGN.open(encoding="utf-8") as fh:
            hdr = next(csv.reader(fh, delimiter="\t"))
            fh.seek(0)
            for row in csv.DictReader(fh, delimiter="\t"):
                design[row.get("target_uid", "")] = row.get("title", "")
    mism = []
    for uid, title in sel:
        if ts.get(uid) != title:
            mism.append((uid, "target_set", ts.get(uid), title))
    chk("留痕·选中题=target_set 现行题（20）", not mism, f"mismatch={len(mism)}")

    # ---------- 汇总 ----------
    npass = sum(1 for f in findings if f[1])
    total = len(findings)
    print(f"\n==== {npass}/{total} PASS ====")
    if args.report:
        p = Path(args.report)
        lines = ["# 008-7 组内自我复核四判据（g7-b007）", "",
                 f"**日期**：2026-12-07｜**判据**：FR-024 覆盖／一致／可复算／留痕", "",
                 "| 判据 | 结果 | 明细 |", "| ---- | ---- | ---- |"]
        for name, ok, detail in findings:
            lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
        lines.append(f"\n**合计**：{npass}/{total} PASS")
        p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"报告 -> {p}")
    g.close()


if __name__ == "__main__":
    main()