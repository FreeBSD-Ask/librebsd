#!/usr/bin/env python3
"""T311 候选表落盘（008-10）：8 卷第 2 章 252 节×5 候选 → title-design/title_candidate/V{NN}-ch1.tsv。

五维：拟选行沿用呈审件人工分（样本列），其余 4 候选按确定性启发式机评预填，
reason 一律标注 mch 预填，交 T317 复核批人工订正。dry-run 默认，--apply 写盘。
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
APPLY = "--apply" in sys.argv
BATCH = "T311-00810"

sys.path.insert(0, str(ROOT / "script"))
from _t311_g10_land_ch2 import VOLS, parse_samples  # noqa: E402

# 人工分（样本拟选五维）解析：T5 C4 S5 D5 R4
def parse_dims(s: str) -> dict:
    d = {}
    for tok in s.split():
        if tok[0] in "TCSDR" and tok[1:].isdigit():
            d[tok[0]] = int(tok[1:])
    return d


def bigrams(s: str) -> set:
    t = "".join(s.split())
    return {t[i:i + 2] for i in range(len(t) - 1)} if len(t) > 1 else {t}


def score_c(title: str) -> int:
    L = len("".join(title.split()))
    if 8 <= L <= 14:
        return 5
    if 15 <= L <= 18:
        return 4
    if 5 <= L <= 7:
        return 4
    if 19 <= L <= 22:
        return 3
    return 2


def score_s(title: str) -> int:
    s = 5
    if "？" in title or "?" in title:
        s -= 2
    for w in ("如何", "为何", "是否", "怎样", "何以"):
        if w in title:
            s -= 2
            break
    n = title.count("的")
    if n >= 3:
        s -= 2
    elif n == 2:
        s -= 1
    if "／" in title or "／" in title:
        s -= 1
    return max(1, s)


def score_r(title: str) -> int:
    has_ascii_name = any(c.isascii() and c.isalpha() for c in title)
    if "？" in title or '"' in title or "'" in title:
        return 3
    return 5 if has_ascii_name else 4


def main() -> None:
    trows = list(csv.DictReader(open(ROOT / "05-卷册大纲" / "映射" / "targets.tsv",
                                     encoding="utf-8"), delimiter="\t"))
    idx = {(r["vol_no"], r["ch_no"], r["sec_no"]): r["node_id"]
           for r in trows if r["level"] == "subsec"}
    cal: list[tuple[str, dict, dict]] = []
    summary = {}
    for vol in VOLS:
        tsv = TD / f"V{vol:02d}.tsv"
        thesis = {}
        for ln in tsv.read_text(encoding="utf-8").split("\n")[1:]:
            if ln.strip():
                f = ln.split("\t")
                thesis[f[0]] = f[5]
        picks = parse_samples(vol)
        out = ["target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"]
        for sid, d in picks.items():
            p = sid.split(".")[1:]
            uid = idx[(str(vol), p[0], f"{p[0]}.{p[1]}.{p[2]}")]
            th = thesis[sid]
            bth = bigrams(th)
            titles = d["cands"]
            bt = [bigrams(t) for t in titles]
            for i, t in enumerate(titles):
                cov = len(bt[i] & bth) / max(1, len(bt[i]))
                T = 5 if cov >= 0.50 else 4 if cov >= 0.36 else 3 if cov >= 0.24 else 2 if cov >= 0.12 else 1
                C = score_c(t)
                S = score_s(t)
                ms = max((len(bt[i] & bt[j]) / max(1, len(bt[i] | bt[j])) for j in range(len(bt)) if j != i), default=0)
                D = 5 if ms <= 0.25 else 4 if ms <= 0.40 else 3 if ms <= 0.55 else 2 if ms <= 0.70 else 1
                R = score_r(t)
                sel = 1 if t == d["pick"] else 0
                if sel and d["dims"]:
                    man = parse_dims(d["dims"])
                    cal.append((sid, man, {"T": T, "C": C, "S": S, "D": D, "R": R}))
                    T, C, S, D, R = man.get("T", T), man.get("C", C), man.get("S", S), man.get("D", D), man.get("R", R)
                total = T + C + S + D + R
                reason = ("呈审拟选；" if sel else "") + "mch预填-待T317复核"
                out.append(f"{uid}\t{sid}\t{i + 1}\t{t}\t{T}\t{C}\t{S}\t{D}\t{R}\t{total}\t{sel}\t{reason}\t{BATCH}")
        if APPLY:
            (TD / "title_candidate" / f"V{vol:02d}-ch2.tsv").write_text(
                "\n".join(out) + "\n", encoding="utf-8", newline="\n")
        summary[f"V{vol:02d}"] = len(out) - 1
    # 校准：拟选行人工 vs 机评
    tot = len(cal)
    within = div = 0
    diffs = {k: 0.0 for k in "TCSDR"}
    for _, man, mac in cal:
        bad = False
        for k in "TCSDR":
            dd = man[k] - mac[k]
            diffs[k] += dd
            if abs(dd) >= 2:
                bad = True
        within += 1
        div += 1 if bad else 0
    print("候选行:", summary, "合计", sum(summary.values()))
    print(f"校准 n={tot}；任一维差≥2 的题 {div}（{div / max(1, tot):.1%}）；各维平均差(人工-机评):",
          {k: round(v / max(1, tot), 2) for k, v in diffs.items()})
    if APPLY:
        print("已写盘")


if __name__ == "__main__":
    main()
