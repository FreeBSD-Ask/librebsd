#!/usr/bin/env python
"""008-10 T303 对账：对 slot_assignment_g10 已判 claims 逐 evidence 重取原文对账。

算法（data-model §六）：按 (source_db, source_table, local_pk, text_column) 重取原文 →
sha256(原始文本) 与 raw_source.text_hash 比对 → NFC／空白规范化后子串定位 quote →
计算 quote_hash。catalog_only／external_pending 归 LOCATOR_GAP，不判哈希不符。

差异表语义（U-11）：diff_class 枚举无“匹配”值，故只写差异行；全匹配不写。
输出：source_reconciliation_g10。
使用：python -I script/_008_g10_reconcile.py [--apply]
"""

import hashlib
import re
import sys
import unicodedata
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
G10 = ROOT / "04-现代研究文献/historical_claims_audit_g10.duckdb"
HC = ROOT / "04-现代研究文献/historical_claims.duckdb"

DB_PATHS = {
    "freebsd-ports": "03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-ports.duckdb",
    "freebsd-hackers": "03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-hackers.duckdb",
    "freebsd-questions": "03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-questions.duckdb",
    "openbsd_mail": "03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb",
    "cuj": "dvd6/ddj/cuj.duckdb",
}
PK_COL = {"messages": "id", "articles": "article_id", "episodes": "id"}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip()


def main() -> int:
    apply = "--apply" in sys.argv
    con = duckdb.connect(str(G10))
    con.execute(f"ATTACH '{HC}' AS hc (READ_ONLY)")
    rows = con.execute(
        """
        SELECT s.claim_id, e.evidence_id, e.quote, r.source_id, r.source_db, r.source_table,
               r.local_pk, r.text_column, r.text_hash, r.locator_kind, r.local_path
        FROM slot_assignment_g10 s
        JOIN hc.claim_evidence ce ON ce.claim_id = s.claim_id
        JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
        JOIN hc.raw_source r ON r.source_id = e.source_id
        ORDER BY s.claim_id, e.evidence_id
        """
    ).fetchall()
    print(f"evidence 行={len(rows)}")

    src_cons = {}
    diffs = []
    stats = {"MATCH": 0, "LOCATOR_GAP": 0, "MISSING": 0, "HASH_MISMATCH": 0, "QUOTE_ANOMALY": 0}
    for (cid, eid, quote, sid, sdb, stbl, pk, tcol, thash, kind, lpath) in rows:
        q = quote or ""
        if kind != "db_text" or not tcol:
            stats["LOCATOR_GAP"] += 1
            diffs.append((cid, eid, sid, kind or "catalog_only", None, thash, None, "LOCATOR_GAP", len(q)))
            continue
        path = DB_PATHS.get(sdb) or (ROOT / lpath if lpath else None)
        if not path or not Path(path).exists():
            stats["MISSING"] += 1
            diffs.append((cid, eid, sid, kind, None, thash, None, "MISSING", len(q)))
            continue
        if sdb not in src_cons:
            src_cons[sdb] = duckdb.connect(str(ROOT / path), read_only=True)
        c = src_cons[sdb]
        pkcol = PK_COL.get(stbl, "id")
        got = c.execute(
            f"SELECT {tcol} FROM {stbl} WHERE CAST({pkcol} AS VARCHAR)=?", [str(pk)]
        ).fetchone()
        if not got or got[0] is None:
            stats["MISSING"] += 1
            diffs.append((cid, eid, sid, kind, None, thash, None, "MISSING", len(q)))
            continue
        text = got[0]
        full_ok = hashlib.sha256(text.encode()).hexdigest() == (thash or "")
        qh = hashlib.sha256(norm(q).encode()).hexdigest() if q else None
        located = norm(q) in norm(text) if q else False
        if not full_ok:
            stats["HASH_MISMATCH"] += 1
            diffs.append((cid, eid, sid, kind, qh, thash, full_ok, "HASH_MISMATCH", len(q)))
        elif not located:
            stats["QUOTE_ANOMALY"] += 1
            diffs.append((cid, eid, sid, kind, qh, thash, full_ok, "QUOTE_ANOMALY", len(q)))
        else:
            stats["MATCH"] += 1

    print("统计:", stats)
    print(f"差异行={len(diffs)}")
    if not apply:
        print("dry-run；加 --apply 写 source_reconciliation_g10")
        return 0
    con.execute("BEGIN TRANSACTION")
    for d in diffs:
        con.execute(
            """INSERT OR REPLACE INTO source_reconciliation_g10
               (claim_id, evidence_id, source_id, locator_kind, quote_hash, source_hash,
                hash_match, diff_class, quote_len, criteria_ver, batch, checked_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?, now())""",
            [d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7], d[8],
             "criteria_v0_20261206", "t303-g10-b001"],
        )
    con.execute("COMMIT")
    print("已写", len(diffs), "行 -> source_reconciliation_g10")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
