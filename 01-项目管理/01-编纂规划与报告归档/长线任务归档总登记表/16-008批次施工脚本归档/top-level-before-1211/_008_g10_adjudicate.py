#!/usr/bin/env python
"""008-10 T301 试点批裁决辅助（临时脚本，不入库）。

读两路盲评 JSON（script/_t301_g10_review_A.json／_B.json）与组库机器预核行，
按 quality-rubric v2.1 §五 规则判定分歧：
  - 任一分维差 >=2，或五态不同 -> 需主会话裁决（列出证据摘要）
  - 否则取两路均分四舍五入为终分，五态取一致值
输出 script/_t301_g10_adjudication.json（供裁决与回写）。
使用：python -I script/_008_g10_adjudicate.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIMS = ["t", "e", "a", "f", "p", "l"]


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        rows = json.load(f)
    return {r["claim_id"]: r for r in rows}


def main() -> int:
    a = load(ROOT / "script/_t301_g10_review_A.json")
    b = load(ROOT / "script/_t301_g10_review_B.json")
    pilot = json.load((ROOT / "script/_t301_g10_pilot_review.json").open(encoding="utf-8"))
    machine = {r["claim_id"]: r for r in pilot}

    ids = sorted(set(a) | set(b))
    missing = [i for i in ids if i not in a or i not in b]
    if missing:
        print(f"缺评 claim: {len(missing)} 条 -> {missing[:5]}", file=sys.stderr)
        return 2

    out = []
    dispute, agree = 0, 0
    for cid in ids:
        ra, rb = a[cid], b[cid]
        diffs = {d: abs(int(ra[d]) - int(rb[d])) for d in DIMS}
        max_diff = max(diffs.values())
        same_verdict = ra["verdict"] == rb["verdict"]
        if max_diff >= 2 or not same_verdict:
            dispute += 1
            out.append(
                {
                    "claim_id": cid,
                    "status": "DISPUTE",
                    "diffs": diffs,
                    "verdict_a": ra["verdict"],
                    "verdict_b": rb["verdict"],
                    "dims_a": {d: ra[d] for d in DIMS},
                    "dims_b": {d: rb[d] for d in DIMS},
                    "note_a": ra.get("note", ""),
                    "note_b": rb.get("note", ""),
                    "machine": {
                        "verdict": machine.get(cid, {}).get("machine_verdict"),
                        "dims": {d: machine.get(cid, {}).get(d) for d in DIMS},
                        "q20": machine.get(cid, {}).get("q20"),
                    },
                }
            )
        else:
            agree += 1
            final = {d: round((int(ra[d]) + int(rb[d])) / 2) for d in DIMS}
            out.append(
                {
                    "claim_id": cid,
                    "status": "AGREE",
                    "final_dims": final,
                    "verdict": ra["verdict"],
                    "reason_code": ra.get("reason_code") or rb.get("reason_code"),
                    "max_diff": max_diff,
                    "machine": {
                        "verdict": machine.get(cid, {}).get("machine_verdict"),
                        "dims": {d: machine.get(cid, {}).get(d) for d in DIMS},
                    },
                }
            )

    (ROOT / "script/_t301_g10_adjudication.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"
    )
    print(f"AGREE={agree} DISPUTE={dispute} -> script/_t301_g10_adjudication.json")
    for r in out:
        if r["status"] == "DISPUTE":
            print(
                f"  {r['claim_id']}: A={r['verdict_a']}{r['dims_a']} B={r['verdict_b']}{r['dims_b']} machine={r['machine']['verdict']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
