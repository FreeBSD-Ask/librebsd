"""008-8 T325 续：判态链自洽复核（只读）。

对 slot_assignment_g8 逐行按 judge.rs v1 的五态守序链从落库六维分重算 verdict，
与落库值比对；并核六维值域、target_uid 的 dg8 卷归属（经 targets.tsv vol_no）、
SS- 落点与 L=5 的对应、reason_code 枚举。
"""

import duckdb

G8 = "04-现代研究文献/historical_claims_audit_g8.duckdb"
TARGETS = "05-卷册大纲/映射/targets.tsv"
DG8 = {"V-006", "V-011", "V-033", "V-057", "V-058", "V-059", "V-069", "V-071"}
REASONS = {"COMPLETE_FIELDS", "COMPLETE_CITATION", "CORRECT_ACCURACY", "REPAIR_PROVENANCE", "SPLIT_TARGET"}


def expected_verdict(t, e, a, f, p, l):
    q20 = 5 * t + 5 * e + 3 * a + 3 * f + 2 * p + 2 * l
    if t < 3 or l < 3 or a < 2:
        return "REJECTED"
    if t >= 4 and e >= 4 and a >= 4 and f >= 4 and p >= 4 and l == 5 and q20 >= 80:
        return "QUALIFIED"
    if t >= 4 and l >= 4 and (e < 4 or p < 4):
        return "NEEDS_EVIDENCE"
    if l == 3:
        return "UNDECIDED"
    return "NEEDS_COMPLETION"


def main():
    con = duckdb.connect(G8, read_only=True)
    rows = con.execute(
        "SELECT claim_id, target_uid, t, e, a, f, p, l, verdict, reason_code, batch "
        "FROM slot_assignment_g8"
    ).fetchall()
    con.close()

    volmap = {}
    with open(TARGETS, encoding="utf-8") as fh:
        fh.readline()
        for line in fh:
            fld = line.rstrip("\n").split("\t")
            if len(fld) >= 4 and fld[3]:
                volmap[fld[0]] = "V-" + fld[3].zfill(3)

    bad = {"dims_out_of_range": [], "verdict_mismatch": [], "uid_not_dg8": [],
           "ss_without_l5": [], "l5_without_ss": [], "bad_reason": []}
    for cid, tuid, t, e, a, f, p, l, v, rc, batch in rows:
        if not all(1 <= x <= 5 for x in (t, e, a, f, p, l)):
            bad["dims_out_of_range"].append((cid, t, e, a, f, p, l))
        if expected_verdict(t, e, a, f, p, l) != v:
            bad["verdict_mismatch"].append((cid, v, expected_verdict(t, e, a, f, p, l), batch))
        vol = volmap.get(tuid)
        if vol not in DG8:
            bad["uid_not_dg8"].append((cid, tuid, vol))
        if tuid.startswith("SS-") and l != 5:
            bad["ss_without_l5"].append((cid, tuid, l))
        if l == 5 and not tuid.startswith("SS-"):
            bad["l5_without_ss"].append((cid, tuid))
        if rc is not None and rc not in REASONS and rc != "OUT_OF_SCOPE":
            bad["bad_reason"].append((cid, rc))

    print("rows", len(rows))
    for k, v in bad.items():
        print(k, len(v), v[:5])


if __name__ == "__main__":
    main()
