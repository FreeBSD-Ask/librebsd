#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一次性汇总 Alloy 收据（008 公理化计算）。临时工具：script/ 不入库。"""
import json
import pathlib
import sys

ROOT = pathlib.Path(r"D:\librebsd\specs\008-claim-doubt-evidence-base\axiomatic\alloy-run")

# 预期：check 的 UNSAT=成立/hold；check 的 SAT=反例/violation；run 的 SAT=可达；run 的 UNSAT=不可达
EXPECT = {
    ("axioms008", "Exhaustive"): "hold",
    ("axioms008", "Disjoint"): "hold",
    ("axioms008", "QualifiedSound"): "hold",
    ("axioms008", "RejectedSound"): "hold",
    ("axioms008", "ConjunctsImplyQ"): "violation",
    ("axioms008", "OldFourExhaustive"): "violation",
    ("axioms008", "gapWitness"): "reachable",
    ("correspondence", "UidUnique"): "hold",
    ("correspondence", "Bijective"): "hold",
    ("correspondence", "NoGhost"): "hold",
    ("correspondence", "NoUnlogged"): "hold",
    ("correspondence", "NoRejectedUsed"): "hold",
    ("correspondence", "NoDupLink"): "hold",
    ("correspondence", "titleCollision"): "reachable",
    ("correspondence", "retitleKeepsLink"): "reachable",
    ("correspondence", "someLink"): "reachable",
    ("correspondence_buggy", "OneClaimPerTarget"): "violation",
    ("correspondence_buggy", "OneTargetPerClaim"): "violation",
    ("correspondence_buggy", "NoGhost"): "violation",
    ("correspondence_buggy", "NoDupHash"): "violation",
    ("title_key_unsat", "run$0"): "unreachable",
}


def actual(cmd_type, has_solution):
    if cmd_type == "check":
        return "hold" if not has_solution else "violation"
    return "reachable" if has_solution else "unreachable"


def main():
    rows = []
    bad = 0
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        rp = d / "receipt.json"
        if not rp.exists():
            continue
        data = json.loads(rp.read_text(encoding="utf-8"))
        cmds = data.get("commands", {})
        for name, c in cmds.items():
            ctype = c.get("type", "?")
            has_sol = "solution" in c
            act = actual(ctype, has_sol)
            exp = EXPECT.get((d.name, name), "?")
            ok = "OK" if exp in ("?", act) else "MISMATCH"
            if ok == "MISMATCH":
                bad += 1
            rows.append((d.name, name, ctype, act, exp, ok))
    out = ["model\tcommand\ttype\tactual\texpected\tcheck"]
    out += ["\t".join(r) for r in rows]
    text = "\n".join(out) + "\n"
    (ROOT / "summary.tsv").write_text(text, encoding="utf-8", newline="\n")
    print(text)
    print("MISMATCH=%d" % bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())