# -*- coding: utf-8 -*-
"""008-8 T301 精判落库（组输出库 slot_assignment_g8）。

用途：把双评审＋裁决后的 review TSV 写入 `04-现代研究文献/historical_claims_audit_g8.duckdb`
的 `slot_assignment_g8`。**dry-run 默认，不写盘**；`--apply` 才写。

review TSV 列（无表头，制表符分隔）：
  claim_id  target_uid  t  e  a  f  p  l  verdict  reason_code  reason

调用纪律（写库门禁）：
  1. `dbtool audit guard-path --db 04-现代研究文献/historical_claims_audit_g8.duckdb` PASS
  2. `dbtool rotate-guard-state pre`
  3. 本脚本 --apply
  4. `dbtool rotate-guard-state post`
  5. 再跑一次 guard-path 复核

幂等：写前按 batch 删除本批旧行（append 语义由批号承担）。
verdict 复核：按 quality-rubric v2.1 守序链从六维复算；不一致默认拒写（--accept 可放行并记 warning）。
"""
import argparse
import sys
from collections import Counter

DB_DEFAULT = "04-现代研究文献/historical_claims_audit_g8.duckdb"
CRITERIA = "criteria_v0_20261206"
TARGET_SET = "target_set_v0_20261206"
JUDGE = "claimaudit-0.1.0-v1(008-8)"
VERDICTS = {"REJECTED", "QUALIFIED", "NEEDS_EVIDENCE", "UNDECIDED", "NEEDS_COMPLETION"}
REASONS = {"COMPLETE_FIELDS", "COMPLETE_CITATION", "CORRECT_ACCURACY", "REPAIR_PROVENANCE", "SPLIT_TARGET"}


def chain_verdict(t, e, a, f, p, l):
    q20 = 5 * t + 5 * e + 3 * a + 3 * f + 2 * p + 2 * l
    if t < 3 or l < 3 or a < 2 or (f < 3):  # F<3 视为不可修（试点保守口径）
        return "REJECTED", q20
    if q20 >= 80 and t >= 4 and e >= 4 and a >= 4 and f >= 4 and p >= 4 and l == 5:
        return "QUALIFIED", q20
    if t >= 4 and l >= 4 and (e < 4 or p < 4):
        return "NEEDS_EVIDENCE", q20
    if l == 3:
        return "UNDECIDED", q20
    return "NEEDS_COMPLETION", q20


def parse(path):
    rows, errs = [], []
    with open(path, "r", encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            c = line.split("\t")
            if len(c) < 10:
                errs.append(f"行 {i}: 列数 {len(c)} < 10")
                continue
            cid, uid = c[0].strip(), c[1].strip()
            try:
                t, e, a, f, p, l = (int(x) for x in c[2:8])
            except ValueError:
                errs.append(f"行 {i}: 六维非整数 {c[2:8]}")
                continue
            verdict, reason = c[8].strip(), c[9].strip()
            if not all(1 <= x <= 5 for x in (t, e, a, f, p, l)):
                errs.append(f"行 {i}: 六维越界 {[t,e,a,f,p,l]}")
                continue
            if verdict not in VERDICTS:
                errs.append(f"行 {i}: verdict 非法 {verdict}")
                continue
            if reason not in REASONS:
                errs.append(f"行 {i}: reason_code 非法 {reason}")
                continue
            cv, q20 = chain_verdict(t, e, a, f, p, l)
            if cv != verdict:
                errs.append(f"行 {i} {cid}: verdict 与守序链不符 填={verdict} 复算={cv} (t/e/a/f/p/l={t}/{e}/{a}/{f}/{p}/{l} Q20={q20})")
                continue
            rows.append((cid, uid, q20 / 100.0, t, e, a, f, p, l, verdict, reason))
    return rows, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="review TSV 路径")
    ap.add_argument("--batch", required=True, help="批号，如 t301-g8-pilot-20261206")
    ap.add_argument("--db", default=DB_DEFAULT)
    ap.add_argument("--reviewer-a", default="008-8-reviewer_a")
    ap.add_argument("--reviewer-b", default="008-8-reviewer_b")
    ap.add_argument("--adjudicator", default="008-8-adjudicator")
    ap.add_argument("--apply", action="store_true", help="显式写盘；缺省 dry-run")
    ap.add_argument("--accept", action="store_true", help="放行 verdict 与守序链不符的行")
    args = ap.parse_args()

    rows, errs = parse(args.file)
    print(f"[landing] mode={'APPLY' if args.apply else 'DRY-RUN'} batch={args.batch} rows={len(rows)} errors={len(errs)}")
    if errs:
        for m in errs[:20]:
            print("  ERR", m)
        if not args.accept:
            print("[landing] 有校验错误，拒写（--accept 可放行）。")
            return 1
    if not rows:
        print("[landing] 无有效行。")
        return 1

    dist = Counter(r[9] for r in rows)
    print("[landing] verdict 分布:", dict(dist))
    dup = [c for c, n in Counter(r[0] for r in rows).items() if n > 1]
    if dup:
        print("[landing] 重复 claim_id:", dup[:10])
        return 1

    if not args.apply:
        for r in rows[:5]:
            print("  sample:", r)
        print("[landing] dry-run：未写盘。")
        return 0

    import duckdb
    con = duckdb.connect(args.db)
    con.execute("BEGIN")
    try:
        con.execute("DELETE FROM slot_assignment_g8 WHERE batch=?", [args.batch])
        for cid, uid, score, t, e, a, f, p, l, verdict, reason in rows:
            con.execute(
                """INSERT INTO slot_assignment_g8
                   (claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,
                    criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,now())""",
                [cid, uid, round(score, 4), t, e, a, f, p, l, verdict, reason,
                 CRITERIA, TARGET_SET, JUDGE, args.batch, args.reviewer_a, args.reviewer_b, args.adjudicator],
            )
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

    got = con.execute("SELECT count(*) FROM slot_assignment_g8 WHERE batch=?", [args.batch]).fetchone()[0]
    print(f"[landing] 已写 {got} 行（batch={args.batch}）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
