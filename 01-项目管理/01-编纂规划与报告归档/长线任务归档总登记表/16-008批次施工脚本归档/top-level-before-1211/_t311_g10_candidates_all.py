#!/usr/bin/env python3
"""T311 候选表批量落盘（008-10）：为所有尚未建候选表的章节生成
title_candidate/V{NN}-ch{NN}.tsv（五候选×五维；拟选行用样本人工分，其余 mch 预填）。"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
APPLY = "--apply" in sys.argv
BATCH = "T311-00810"
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]
row_re = re.compile(r"^\|\s*(V\d+\.\d+\.\d+\.\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")


def parse_dims(s: str) -> dict:
    d = {}
    for tok in s.split():
        if tok and tok[0] in "TCSDR" and tok[1:].isdigit():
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
    return max(1, s)


def score_r(title: str) -> int:
    if "？" in title or '"' in title or "'" in title:
        return 3
    return 5 if any(ch.isascii() and ch.isalpha() for ch in title) else 4


def main() -> None:
    targets = list(csv.DictReader(open(ROOT / "05-卷册大纲" / "映射" / "targets.tsv",
                                      encoding="utf-8"), delimiter="\t"))
    idx = {(r["vol_no"], r["ch_no"], r["sec_no"]): r["node_id"]
           for r in targets if r["level"] == "subsec"}
    stats = {}
    for vol in VOLS:
        thesis = {}
        for ln in (TD / f"V{vol:02d}.tsv").read_text(encoding="utf-8").split("\n")[1:]:
            if ln.strip():
                f = ln.split("\t")
                thesis[f[0]] = f[5]
        rows = {}
        for sp in sorted(WAVE.glob(f"008-10-V{vol}第*.md")):
            if "任务书" in sp.name:
                continue
            for ln in sp.read_text(encoding="utf-8").split("\n"):
                m = row_re.match(ln.strip())
                if not m:
                    continue
                sid, old, cands, dims = m.groups()
                rows[sid] = {"old": old, "cands": [c.strip() for c in cands.split("／") if c.strip()],
                             "dims": dims}
        groups: dict[str, list[str]] = {}
        for sid in rows:
            ch = sid.split(".")[1]
            groups.setdefault(ch, []).append(sid)
        for ch, sids in groups.items():
            outp = TD / "title_candidate" / f"V{vol:02d}-ch{ch}.tsv"
            if outp.exists():
                continue
            lines = ["target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"]
            for sid in sorted(sids):
                d = rows[sid]
                parts = sid.split(".")[1:]
                uid = idx[(str(vol), parts[0], f"{parts[0]}.{parts[1]}.{parts[2]}")]
                th = thesis[sid]
                bth = bigrams(th)
                bt = [bigrams(t) for t in d["cands"]]
                man = parse_dims(d["dims"])
                for i, t in enumerate(d["cands"]):
                    cov = len(bt[i] & bth) / max(1, len(bt[i]))
                    T = 5 if cov >= 0.50 else 4 if cov >= 0.36 else 3 if cov >= 0.24 else 2 if cov >= 0.12 else 1
                    C = score_c(t)
                    S = score_s(t)
                    ms = max((len(bt[i] & bt[j]) / max(1, len(bt[i] | bt[j])) for j in range(len(bt)) if j != i), default=0)
                    D = 5 if ms <= 0.25 else 4 if ms <= 0.40 else 3 if ms <= 0.55 else 2 if ms <= 0.70 else 1
                    R = score_r(t)
                    sel = 1 if i == 0 else 0
                    if sel and man:
                        T, C, S, D, R = man.get("T", T), man.get("C", C), man.get("S", S), man.get("D", D), man.get("R", R)
                    reason = ("呈审拟选；" if sel else "") + "mch预填-待T317复核"
                    lines.append(f"{uid}\t{sid}\t{i + 1}\t{t}\t{T}\t{C}\t{S}\t{D}\t{R}\t{T + C + S + D + R}\t{sel}\t{reason}\t{BATCH}")
            if APPLY:
                outp.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            stats[outp.name] = len(lines) - 1
    print(len(stats), "表：", stats)
    if not APPLY:
        print("dry-run")


if __name__ == "__main__":
    main()
