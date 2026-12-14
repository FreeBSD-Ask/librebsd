#!/usr/bin/env python3
"""补全工程工作单生成（008-10）：把八卷 skeleton 与 claim 库按二元组重叠匹配。

输出 script/_fill_worklist3.tsv：每 skeleton 取前 3 个候选 claim（覆盖率≥0.25）。
只读；不写任何树内文件。
"""
import re
from collections import defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]


def bigrams(s: str) -> set:
    t = "".join(s.split())
    return {t[i:i + 3] for i in range(len(t) - 2)} if len(t) > 2 else {t}


def main() -> None:
    con = duckdb.connect(str(ROOT / "04-现代研究文献" / "historical_claims.duckdb"), read_only=True)
    claims = con.execute(
        "SELECT claim_id, claim_text, evidence_level FROM claim WHERE claim_text IS NOT NULL"
    ).fetchall()
    con.close()
    inv: dict[str, list[int]] = defaultdict(list)
    cbg = []
    for i, (cid, txt, lvl) in enumerate(claims):
        b = bigrams(txt)
        cbg.append(b)
        for g in b:
            inv[g].append(i)
    out = ["vol\tfile\tclaim_id\tlevel\tcoverage"]
    n_skel = 0
    for v in VOLS:
        for p in (ROOT / "05-卷册大纲").glob(f"第{v}卷*"):
            for f in p.rglob("*.md"):
                head = f.read_text(encoding="utf-8")[:600]
                if not re.search(r"^status: skeleton", head, re.M):
                    continue
                m = re.search(r"^thesis: (.*)$", head, re.M)
                th = m.group(1) if m else f.stem
                b = bigrams(th)
                cand = defaultdict(int)
                for g in b:
                    for i in inv.get(g, ()):
                        cand[i] += 1
                scored = []
                for i, hit in cand.items():
                    cov = len(cbg[i] & b) / max(1, len(cbg[i]))
                    if cov >= 0.40:
                        scored.append((cov, i))
                scored.sort(reverse=True)
                for cov, i in scored[:3]:
                    cid, _txt, lvl = claims[i]
                    out.append(f"V{v:02d}\t{f.name}\t{cid}\t{lvl}\t{cov:.2f}")
                n_skel += 1
    (ROOT / "script" / "_fill_worklist3.tsv").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"skeleton {n_skel}；匹配行 {len(out) - 1}")


if __name__ == "__main__":
    main()
