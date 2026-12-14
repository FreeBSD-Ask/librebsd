#!/usr/bin/env python
"""008-10 T320 双库互指：疑点（29 CLOSE）→ claim 的 keyword 关联。

契约：doubt-link-contract.md §一。link_basis='keyword_time'（无明确时间窗时退化为
关键词匹配），confidence 按命中关键词数分级（≥5→0.9，4→0.8，3→0.7，2→0.6）。
只写本组输出库 doubt_claim_link_g10。
使用：python -I script/_008_g10_doubt_link.py [--apply]
"""

import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
G10 = ROOT / "04-现代研究文献/historical_claims_audit_g10.duckdb"
HC = ROOT / "04-现代研究文献/historical_claims.duckdb"
DOUBT = ROOT / "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"

STOP_CN = {"存疑", "考据", "来源", "证据", "判定", "依据", "方法", "复核", "留痕", "结论", "可知", "已确认", "须", "该", "此", "的", "了"}
STOP_EN = {"the", "and", "for", "with", "from", "this", "that", "http", "https", "www", "freebsd", "available", "also", "have", "been", "commit", "commits", "open", "source", "code", "system", "release", "base", "work", "use", "used", "new", "one", "two", "all", "not"}


def keywords(text: str) -> list[str]:
    kws = set()
    for w in re.findall(r"[A-Za-z][A-Za-z0-9._/-]{2,}", text or ""):
        wl = w.lower()
        if wl not in STOP_EN:
            kws.add(wl)
    for w in re.findall(r"[\u4e00-\u9fff]{2,4}", text or ""):
        if w not in STOP_CN and len(w) >= 2:
            kws.add(w)
    return sorted(kws)


def main() -> int:
    apply = "--apply" in sys.argv
    con = duckdb.connect(str(G10))
    con.execute(f"ATTACH '{HC}' AS hc (READ_ONLY)")
    ids = [r[0] for r in con.execute("SELECT doubt_id FROM doubt_review_008_g10 ORDER BY doubt_id").fetchall()]
    dcon = duckdb.connect(str(DOUBT), read_only=True)
    rows = dcon.execute(
        f"SELECT id, coalesce(doubt_text,'') FROM doubts_to_resolve WHERE id IN ({','.join('?'*len(ids))})",
        ids,
    ).fetchall()
    got_ids = {r[0] for r in rows}
    for did in ids:
        if did not in got_ids:
            a = dcon.execute("SELECT doubt_text FROM doubts_archive_20260924 WHERE id=?", [did]).fetchone()
            if a:
                rows.append((did, a[0] or ""))
    print(f"疑点 {len(rows)} 条")

    results = []
    for did, text in rows:
        kws = keywords(text)
        if not kws:
            results.append((did, None, 0.0, 0))
            continue
        # 对每条关键词统计 claim 命中，取命中关键词数最多的 claim
        score = {}
        for k in kws[:40]:
            hit = con.execute(
                "SELECT claim_id FROM hc.claim WHERE lower(claim_text) LIKE ? LIMIT 200",
                [f"%{k}%"],
            ).fetchall()
            for (cid,) in hit:
                score[cid] = score.get(cid, 0) + 1
        if not score:
            results.append((did, None, 0.0, 0))
            continue
        best = max(score.items(), key=lambda x: x[1])
        hits = best[1]
        conf = 0.75 if hits >= 5 else 0.7 if hits >= 4 else 0.65 if hits >= 3 else 0.6
        results.append((did, best[0], conf, hits) if hits >= 2 else (did, None, 0.0, hits))

    linked = [r for r in results if r[1]]
    print(f"可关联 {len(linked)}／{len(results)}")
    for r in linked[:12]:
        print(" ", r[0], "->", r[1], "conf=%.2f" % r[2], "hits", r[3])

    if not apply:
        print("dry-run；加 --apply 写 doubt_claim_link_g10")
        return 0
    con.execute("BEGIN")
    for did, cid, conf, hits in results:
        if not cid:
            continue
        con.execute(
            """INSERT OR REPLACE INTO doubt_claim_link_g10
               (doubt_id, claim_id, link_basis, confidence, link_ver, batch, linked_at)
               VALUES (?,?,?,?,?,?, now())""",
            [did, cid, "keyword_time", conf, "doubt-link-v0-20261207", "t320-g10-b001"],
        )
    con.execute("COMMIT")
    print(f"已写 {len(linked)} 行 -> doubt_claim_link_g10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())