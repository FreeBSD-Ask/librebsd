# -*- coding: utf-8 -*-
"""008-7 卷域综合组：卷/章队列与基线清点（只读临时脚本，不入库）。"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTLINE = ROOT / "05-卷册大纲"
VOLS = [3, 7, 23, 38, 41, 60, 62]

status_re = re.compile(r"^status:\s*(\S+)\s*$", re.M)


def find_vol_dir(vol: int) -> Path:
    prefix = f"第{vol:02d}卷-"
    for p in OUTLINE.iterdir():
        if p.is_dir() and p.name.startswith(prefix):
            return p
    raise SystemExit(f"volume dir not found: {vol}")


def main() -> None:
    rows = []
    for vol in VOLS:
        vd = find_vol_dir(vol)
        for ch in sorted(vd.iterdir()):
            if not ch.is_dir() or not re.match(r"^第\d+章-", ch.name):
                continue
            counts = {"filled": 0, "skeleton": 0, "closed": 0, "other": 0}
            for md in ch.rglob("*.md"):
                text = md.read_text(encoding="utf-8", errors="replace")
                m = status_re.search(text)
                st = m.group(1) if m else "none"
                counts[st if st in counts else "other"] += 1
            total = sum(counts.values())
            rows.append(
                {
                    "vol": f"V{vol:02d}",
                    "chapter": ch.name.split("-", 1)[0],
                    "chapter_title": ch.name.split("-", 1)[1] if "-" in ch.name else "",
                    "total": total,
                    "filled": counts["filled"],
                    "skeleton": counts["skeleton"],
                    "closed": counts["closed"],
                    "other": counts["other"],
                }
            )
    out = ROOT / "script" / "_008_7_queue.tsv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["vol", "chapter", "chapter_title", "total", "filled", "skeleton", "closed", "other"],
            delimiter="\t",
        )
        w.writeheader()
        w.writerows(rows)
    agg = {}
    for r in rows:
        a = agg.setdefault(r["vol"], {"ch": 0, "total": 0, "filled": 0, "skeleton": 0, "closed": 0, "other": 0})
        a["ch"] += 1
        for k in ("total", "filled", "skeleton", "closed", "other"):
            a[k] += r[k]
    print("vol\tchapters\ttotal\tfilled\tskeleton\tclosed\tother")
    for v in agg:
        a = agg[v]
        print(f"{v}\t{a['ch']}\t{a['total']}\t{a['filled']}\t{a['skeleton']}\t{a['closed']}\t{a['other']}")
    print(f"rows -> {out}")


if __name__ == "__main__":
    main()
