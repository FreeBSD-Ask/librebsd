#!/usr/bin/env python3
"""按卷受限的 skeleton↔claim 匹配（008-10）：只用落在本卷的 claim，三元组重叠打分。"""
import re
from collections import defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]


def tri(s: str) -> set:
    t = "".join(s.split())
    return {t[i:i + 3] for i in range(len(t) - 2)} if len(t) > 2 else {t}


def main() -> None:
    con = duckdb.connect(str(ROOT / "04-现代研究文献" / "historical_claims_audit_g10.duckdb"), read_only=True)
    rows = con.execute("SELECT claim_id, target_uid FROM slot_assignment_g10").fetchall()
    vol_of = {cid: int(uid.split("-")[1]) for cid, uid in rows if uid and uid.startswith("V-")}
    con.close()
    con = duckdb.connect(str(ROOT / "04-现代研究文献" / "historical_claims.duckdb"), read_only=True)
    ids = list(vol_of)
    texts = {}
    ph = ",".join(["?"] * len(ids))
    for cid, txt, lvl in con.execute(
            f"SELECT claim_id, claim_text, evidence_level FROM claim WHERE claim_id IN ({ph})", ids).fetchall():
        if txt:
            texts[cid] = (txt, lvl)
    con.close()
    by_vol = defaultdict(list)
    for cid, v in vol_of.items():
        if cid in texts:
            by_vol[v].append(cid)
    out = []
    for v in VOLS:
        cpool = [(cid, tri(texts[cid][0]), texts[cid][1]) for cid in by_vol[v]]
        for p in (ROOT / "05-卷册大纲").glob(f"第{v}卷*"):
            for f in p.rglob("*.md"):
                head = f.read_text(encoding="utf-8")[:600]
                if not re.search(r"^status: skeleton", head, re.M):
                    continue
                m = re.search(r"^thesis: (.*)$", head, re.M)
                b = tri(m.group(1) if m else f.stem)
                scored = []
                for cid, c3, lvl in cpool:
                    cov = len(c3 & b) / max(1, len(b))
                    if cov >= 0.30:
                        scored.append((cov, cid, lvl))
                scored.sort(reverse=True)
                for cov, cid, lvl in scored[:2]:
                    out.append(f"V{v:02d}\t{f.name}\t{cid}\t{lvl}\t{cov:.2f}")
    Path(ROOT / "script" / "_fill_worklist2.tsv").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("matches:", len(out))
    for line in out[:15]:
        print(line)


if __name__ == "__main__":
    main()
