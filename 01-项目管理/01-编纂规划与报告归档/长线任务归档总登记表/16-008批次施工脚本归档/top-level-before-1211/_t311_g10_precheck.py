#!/usr/bin/env python3
"""T311 落账预检（008-10）：把样本拟选题代入 title-design 副本，算 C8b 尾簇/C8c/C8d/C8e。

只读；不写正式台账。输出 script/_t311_g10_precheck.json。
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]

row_re = re.compile(r"^\|\s*(V\d+\.\d+\.\d+\.\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")


def parse_sample(vol: int) -> dict[str, dict]:
    p = WAVE / f"008-10-V{vol}第1章五候选全章.md"
    out: dict[str, dict] = {}
    for ln in p.read_text(encoding="utf-8").split("\n"):
        m = row_re.match(ln.strip())
        if not m:
            continue
        sid, old, cands, dims = m.groups()
        cand_list = [c.strip() for c in cands.split("／") if c.strip()]
        if len(cand_list) < 5:
            print(f"WARN {sid}: 候选数 {len(cand_list)}")
        out[sid] = {"old": old, "pick": cand_list[0], "n_cand": len(cand_list), "dims": dims}
    return out


def tail2(title: str) -> str:
    t = "".join(title.split())
    return t[-2:] if len(t) >= 2 else t


def main() -> None:
    report: dict = {}
    for vol in VOLS:
        tsv = TD / f"V{vol:02d}.tsv"
        lines = tsv.read_text(encoding="utf-8").split("\n")
        hdr = lines[0].split("\t")
        ti = hdr.index("title")
        si = hdr.index("subsection_id")
        exists: dict[str, str] = {}
        for ln in lines[1:]:
            if not ln.strip():
                continue
            f = ln.split("\t")
            exists[f[si]] = f[ti]
        picks = parse_sample(vol)
        miss = [s for s in picks if s not in exists]
        old_mismatch = [s for s, d in picks.items() if s in exists and exists[s] != d["old"]]
        merged = dict(exists)
        for s, d in picks.items():
            if s in merged:
                merged[s] = d["pick"]
        # C8b 尾簇（全卷）
        tc = Counter(tail2(t) for t in merged.values())
        over = {k: v for k, v in tc.items() if v > 3}
        # 现状基线对照（落账前）
        tc0 = Counter(tail2(t) for t in exists.values())
        over0 = {k: v for k, v in tc0.items() if v > 3}
        # C8c
        c8c = [s for s, t in merged.items() if t.count("的") > 2]
        # 信息统计
        n = len(merged)
        hasde = sum(1 for t in merged.values() if "的" in t)
        len8_12 = sum(1 for t in merged.values() if 8 <= len(t) <= 12)
        report[f"V{vol:02d}"] = {
            "tsv_rows": len(exists),
            "sample_rows": len(picks),
            "missing_in_tsv": miss,
            "old_title_mismatch": old_mismatch,
            "c8b_over_before": over0,
            "c8b_over_after": over,
            "c8b_new_over_detail": {
                k: [s for s, t in merged.items() if tail2(t) == k] for k in over
                if k not in over0 or over[k] > over0.get(k, 0)
            },
            "c8c_over": c8c,
            "de_ratio": f"{hasde}/{n}",
            "len8_12": f"{len8_12}/{n}",
        }
    outp = ROOT / "script" / "_t311_g10_precheck.json"
    outp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for v, r in report.items():
        print(f"{v}: tsv={r['tsv_rows']} sample={r['sample_rows']} miss={len(r['missing_in_tsv'])} "
              f"olddiff={len(r['old_title_mismatch'])} c8b_before={r['c8b_over_before']} "
              f"c8b_after={r['c8b_over_after']} c8c={len(r['c8c_over'])} 的={r['de_ratio']}")


if __name__ == "__main__":
    main()
