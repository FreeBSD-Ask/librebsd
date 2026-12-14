#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""临时：解析 Alloy exec 的 receipt.json，按命令类型判定 hold/violation/reachable/unreachable。
check: 无解=hold(反例不存在)；有解=反例(expected_violation)。
run:   有解=reachable；无解=unreachable。
仅用于本批核对，不入库、不被规则引用。"""
import json, sys, glob, os

EXPECT = {
    "axioms008":            {"check": 11, "run": 1},
    "correspondence":       {"check": 6,  "run": 3},
    "correspondence_buggy": {"check": 4,  "run": 0},
    "title_key_unsat":      {"check": 0,  "run": 1},
}

def classify(receipt):
    cmds = receipt.get("commands", {})
    rows = []
    for name, c in cmds.items():
        typ = c.get("type")
        has_sol = "solution" in c and bool(c.get("solution"))
        if typ == "check":
            outcome = "expected_violation" if has_sol else "hold"
        else:  # run
            outcome = "reachable" if has_sol else "unreachable"
        rows.append((name, typ, has_sol, outcome))
    return rows

def main(base):
    total = {"check": 0, "run": 0}
    tally = {"hold": 0, "expected_violation": 0, "reachable": 0, "unreachable": 0}
    mism = []
    for model in sorted(EXPECT):
        path = os.path.join(base, model, "receipt.json")
        if not os.path.exists(path):
            print(f"[MISSING] {model}"); continue
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        rows = classify(r)
        c = sum(1 for x in rows if x[1] == "check")
        rn = sum(1 for x in rows if x[1] == "run")
        print(f"\n== {model}: {len(rows)} cmds (check={c}, run={rn}) ==")
        for name, typ, has_sol, outcome in rows:
            print(f"  {name:22s} {typ:5s} sol={has_sol}  -> {outcome}")
            tally[outcome] += 1
        total["check"] += c; total["run"] += rn
        if c != EXPECT[model]["check"] or rn != EXPECT[model]["run"]:
            mism.append(f"{model} cmd-count {c}/{rn} != {EXPECT[model]}")
    print("\n== TOTALS ==")
    print(f" commands: check={total['check']} run={total['run']} total={total['check']+total['run']}")
    print(f" hold={tally['hold']} expected_violation={tally['expected_violation']} reachable={tally['reachable']} unreachable={tally['unreachable']}")
    print(f" cmd-count mismatches: {mism if mism else 'none'}")
    return 0 if not mism else 1

if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "_tmp/alloy-out"
    sys.exit(main(base))