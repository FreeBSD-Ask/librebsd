"""008-8 T303 原始库哈希对账（2026-12-07）：按 (source_db, source_table, local_pk, text_column)
重取本地原文 → NFC／空白规范化 → 子串定位 → 引文哈希与源级哈希对照。

契约（U-07）：`source_reconciliation.diff_class` 五值均为差异类（MISSING／HASH_MISMATCH／
LOCATOR_GAP／VERSION_DRIFT／QUOTE_ANOMALY），无 MATCH 值；本脚本按“差异台账”使用，
一致行只计数不入表（若须全行入表须走 ADR 增枚举）。

输入：g8 组库 slot_assignment_g8 的 2 348 条已判 claim、claim 库、raw_source、raw-locator-registry.tsv
输出：script/008_8/reconciliation_g8.tsv（差异行）、reconciliation_summary.json
"""

import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter

import duckdb

BASE = "script/008_8"
REGISTRY = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
G8_DB = "04-现代研究文献/historical_claims_audit_g8.duckdb"
BATCH = "t303-g8-b001-20261207"
CRITERIA_VER = "criteria_v0_20261206"


def norm(s):
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    # HTML／提取产物常见“标点前空格”（如 procedure .），属空白规范化范围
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
    g8 = duckdb.connect(G8_DB, read_only=True)
    cids = [r[0] for r in g8.execute("SELECT DISTINCT claim_id FROM slot_assignment_g8").fetchall()]
    g8.close()
    ids_sql = ",".join("'" + c.replace("'", "''") + "'" for c in cids)
    con = duckdb.connect(CLAIM_DB, read_only=True)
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
            # 与 dbtool raw 的 text_expr 同口径：body／message_body 空值时回落到
            # subject／message_subject（raw.rs::text_expr）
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
            if not got:
                cache[key] = (None, "ROW_NOT_FOUND")
            else:
                cache[key] = (got[0][0], None)
        except Exception as exc:  # 本地库缺文件／表／列等，一律定位器缺口
            cache[key] = (None, f"LOCAL_ERROR:{type(exc).__name__}")
        return cache[key]

    diffs = []
    tally = Counter()
    for rec in records:
        quote = rec["quote"]
        quote_len = len(quote) if quote else 0
        lk = rec["locator_kind"] or "external_pending"
        base = {
            "claim_id": rec["claim_id"],
            "evidence_id": rec["evidence_id"],
            "source_id": rec["source_id"] or "",
            "locator_kind": lk,
            "quote_hash": sha256_hex(norm(quote)) if quote else "",
            "source_hash": rec["text_hash"] or "",
            "hash_match": "",
            "diff_class": "",
            "quote_len": quote_len,
            "criteria_ver": CRITERIA_VER,
            "batch": BATCH,
        }
        if lk in ("catalog_only", "external_pending"):
            base["diff_class"] = "LOCATOR_GAP"
            tally["LOCATOR_GAP"] += 1
            diffs.append(base)
            continue
        if not quote:
            base["diff_class"] = "MISSING"
            tally["MISSING"] += 1
            diffs.append(base)
            continue
        text, err = get_local_text(rec)
        if text is None:
            base["diff_class"] = "LOCATOR_GAP"
            tally["LOCATOR_GAP"] += 1
            base["hash_match"] = "NULL"
            diffs.append(base)
            continue
        local_hash = sha256_hex(str(text))
        hash_match = bool(rec["text_hash"]) and local_hash == rec["text_hash"]
        base["hash_match"] = bool(hash_match)
        base["source_hash"] = rec["text_hash"] or local_hash
        qn = norm(quote)
        tn = norm(text)
        quote_found = (quote in text) or (qn in tn)
        if hash_match and quote_found:
            tally["MATCH"] += 1
            continue
        if hash_match and not quote_found:
            base["diff_class"] = "QUOTE_ANOMALY"
            tally["QUOTE_ANOMALY"] += 1
        elif (not hash_match) and quote_found:
            base["diff_class"] = "VERSION_DRIFT"
            tally["VERSION_DRIFT"] += 1
        else:
            base["diff_class"] = "HASH_MISMATCH"
            tally["HASH_MISMATCH"] += 1
        diffs.append(base)

    cols_out = ["claim_id", "evidence_id", "source_id", "locator_kind", "quote_hash",
                "source_hash", "hash_match", "diff_class", "quote_len", "criteria_ver", "batch"]
    with open(f"{BASE}/reconciliation_g8.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols_out) + "\n")
        for d in diffs:
            fh.write("\t".join(str(d.get(c, "")) for c in cols_out) + "\n")

    summary = {
        "batch": BATCH,
        "checked_evidence": len(records),
        "distinct_sources": len({r["source_id"] for r in records}),
        "tally": dict(sorted(tally.items())),
        "diff_rows": len(diffs),
        "note": "diff_class 无 MATCH 值：一致行只计数，不入 source_reconciliation_g8（U-07）",
    }
    with open(f"{BASE}/reconciliation_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
