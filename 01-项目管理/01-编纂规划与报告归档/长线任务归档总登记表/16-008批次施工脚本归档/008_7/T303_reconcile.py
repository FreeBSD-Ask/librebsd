# -*- coding: utf-8 -*-
"""008-7 · T303 试点对账：对 T301 试点 40 条 claim 的 evidence 逐条重取本地原文，
NFC／空白规范化 → 子串定位 → 引文哈希与源级哈希对照。
差异行写组库 source_reconciliation_g7；一致行只计数（diff_class 无 MATCH 值，U-11）。
口径与 008-9／008-10 同法。缺省 dry-run；--apply 写库。
"""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "script" / "008_7"
REGISTRY = ROOT / "11-元数据接口" / "09-文件夹数据库索引" / "raw-locator-registry.tsv"
CLAIM_DB = ROOT / "04-现代研究文献" / "historical_claims.duckdb"
GDB = ROOT / "04-现代研究文献" / "historical_claims_audit_g7.duckdb"
SRC_BATCH = "008-7-t301-pilot-20261206"
BATCH = "008-7-t303-pilot-20261206"
CRITERIA_VER = "criteria_v0_20261206"


def norm(s):
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    return s.strip()


def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_registry():
    reg = {}
    with open(REGISTRY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("source_db") and r.get("source_table"):
                reg[(r["source_db"], r["source_table"])] = r
    return reg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-batch", default=SRC_BATCH)
    ap.add_argument("--batch", default=BATCH)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    src_batch = args.src_batch
    batch = args.batch

    con = duckdb.connect(str(GDB), read_only=True)
    cids = [r[0] for r in con.execute(
        "SELECT claim_id FROM slot_assignment_g7 WHERE batch=? ORDER BY claim_id", [src_batch]
    ).fetchall()]
    con.close()
    if not cids:
        raise SystemExit("试点批无 claim")
    ids_sql = ",".join("'" + c.replace("'", "''") + "'" for c in cids)

    con = duckdb.connect(str(CLAIM_DB), read_only=True)
    rows = con.execute(
        f"""
        SELECT ce.claim_id, ce.evidence_id, e.quote, e.source_id,
               r.source_db, r.source_table, r.local_pk, r.text_column,
               r.text_hash, r.locator_kind, r.local_path
        FROM claim_evidence ce
        JOIN evidence e ON e.evidence_id = ce.evidence_id
        LEFT JOIN raw_source r ON r.source_id = e.source_id
        WHERE ce.claim_id IN ({ids_sql})
        ORDER BY ce.claim_id, ce.evidence_id
        """
    ).fetchall()
    cols = ["claim_id", "evidence_id", "quote", "source_id", "source_db", "source_table",
            "local_pk", "text_column", "text_hash", "locator_kind", "local_path"]
    records = [dict(zip(cols, r)) for r in rows]
    con.close()

    reg = load_registry()
    cache = {}
    local_cons = {}

    def get_local_text(rec):
        key = (rec["local_path"], rec["source_table"], rec["local_pk"])
        if key in cache:
            return cache[key]
        try:
            lp = rec["local_path"]
            regrow = reg.get((rec["source_db"], rec["source_table"]))
            idcol = (regrow or {}).get("id_column") or "id"
            textcol = (regrow or {}).get("text_column") or rec["text_column"]
            table = (regrow or {}).get("text_table") or rec["source_table"]
            if textcol == "body":
                texpr = "coalesce(nullif(trim(body), ''), subject)"
            elif textcol == "message_body":
                texpr = "coalesce(nullif(trim(message_body), ''), message_subject)"
            else:
                texpr = f"CAST({textcol} AS VARCHAR)"
            if not lp:
                cache[key] = (None, "NO_PATH")
                return cache[key]
            if lp not in local_cons:
                local_cons[lp] = duckdb.connect(lp, read_only=True)
            sql = (
                f"SELECT {texpr} FROM {table} "
                f"WHERE regexp_replace(CAST({idcol} AS VARCHAR), '[[:space:]]', '', 'g') = ?"
            )
            pk = re.sub(r"\s+", "", str(rec["local_pk"] or ""))
            got = local_cons[lp].execute(sql, [pk]).fetchall()
            cache[key] = (got[0][0], None) if got else (None, "ROW_NOT_FOUND")
        except Exception as exc:
            cache[key] = (None, f"LOCAL_ERROR:{type(exc).__name__}")
        return cache[key]

    diffs = []
    tally = Counter()
    for rec in records:
        quote = rec["quote"]
        quote_len = len(quote) if quote else 0
        lk = rec["locator_kind"] or "external_pending"
        base = {
            "claim_id": rec["claim_id"], "evidence_id": rec["evidence_id"],
            "source_id": rec["source_id"] or "", "locator_kind": lk,
            "quote_hash": sha256_hex(norm(quote)) if quote else "",
            "source_hash": rec["text_hash"] or "", "hash_match": "",
            "diff_class": "", "quote_len": quote_len,
            "criteria_ver": CRITERIA_VER, "batch": batch,
        }
        if lk in ("catalog_only", "external_pending"):
            base["diff_class"] = "LOCATOR_GAP"; tally["LOCATOR_GAP"] += 1; diffs.append(base); continue
        if not quote:
            base["diff_class"] = "MISSING"; tally["MISSING"] += 1; diffs.append(base); continue
        text, err = get_local_text(rec)
        if text is None:
            base["diff_class"] = "LOCATOR_GAP"; tally["LOCATOR_GAP"] += 1
            base["hash_match"] = "NULL"; diffs.append(base); continue
        local_hash = sha256_hex(str(text))
        hash_match = bool(rec["text_hash"]) and local_hash == rec["text_hash"]
        base["hash_match"] = bool(hash_match)
        base["source_hash"] = rec["text_hash"] or local_hash
        qn, tn = norm(quote), norm(text)
        quote_found = (quote in text) or (qn in tn)
        if hash_match and quote_found:
            tally["MATCH"] += 1; continue
        if hash_match and not quote_found:
            base["diff_class"] = "QUOTE_ANOMALY"; tally["QUOTE_ANOMALY"] += 1
        elif (not hash_match) and quote_found:
            base["diff_class"] = "VERSION_DRIFT"; tally["VERSION_DRIFT"] += 1
        else:
            base["diff_class"] = "HASH_MISMATCH"; tally["HASH_MISMATCH"] += 1
        diffs.append(base)

    cols_out = ["claim_id", "evidence_id", "source_id", "locator_kind", "quote_hash",
                "source_hash", "hash_match", "diff_class", "quote_len", "criteria_ver", "batch"]
    out = BASE / f"{batch}.tsv"
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols_out) + "\n")
        for d in diffs:
            fh.write("\t".join(str(d.get(c, "")) for c in cols_out) + "\n")

    summary = {
        "batch": batch, "checked_evidence": len(records),
        "distinct_sources": len({r["source_id"] for r in records}),
        "tally": dict(sorted(tally.items())), "diff_rows": len(diffs),
        "note": "diff_class 无 MATCH 值：一致行只计数，不入 source_reconciliation_g7（U-11）",
    }
    with open(BASE / f"{batch}_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(f"差异明细 -> {out}")

    if not args.apply:
        print("dry-run；加 --apply 写组库 source_reconciliation_g7")
        return
    con = duckdb.connect(str(GDB))
    con.execute("BEGIN")
    # 主键 (claim_id, evidence_id) 不带 batch：清掉本组试点与本批旧行，按最新全量批重写。
    con.execute(
        "DELETE FROM source_reconciliation_g7 WHERE batch IN ('008-7-t303-pilot-20261206', ?)",
        [batch],
    )
    payload = []
    seen = set()
    for d in diffs:
        key = (d["claim_id"], d["evidence_id"])
        if key in seen:
            continue
        seen.add(key)
        hm = d["hash_match"]
        hm_val = None if hm == "NULL" else (bool(hm) if hm != "" else None)
        payload.append([d["claim_id"], d["evidence_id"], d["source_id"], d["locator_kind"],
                        d["quote_hash"] or None, d["source_hash"] or None, hm_val,
                        d["diff_class"], d["quote_len"], d["criteria_ver"], d["batch"]])
    con.executemany(
        """INSERT OR REPLACE INTO source_reconciliation_g7
           (claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,hash_match,
            diff_class,quote_len,criteria_ver,batch,checked_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,now())""",
        payload,
    )
    con.execute("COMMIT")
    n = con.execute("SELECT count(*) FROM source_reconciliation_g7 WHERE batch=?", [batch]).fetchone()[0]
    con.close()
    print(f"已写入 {n} 行 -> {GDB}")


if __name__ == "__main__":
    main()
