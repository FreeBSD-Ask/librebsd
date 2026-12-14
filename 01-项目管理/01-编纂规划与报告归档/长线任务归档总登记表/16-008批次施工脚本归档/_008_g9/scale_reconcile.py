"""008-9 T303 放量：对 slot_assignment_g9 全量 claim 的 evidence 逐条本地重取原文对账。

口径与试点一致（`reconcile_pilot.py`）：NFC＋空白折叠＋标点前空白去噪；`text_expr` 回落
（body／message_body 空值→subject／message_subject）；`diff_class` 无 MATCH 值，按差异台账用。
排除试点批 40 条（已对账），其余全量；输出差异行与汇总，SQL 分批写 source_reconciliation_g9。
"""

import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict

import duckdb

BASE = "script/_008_g9"
GROUP_DB = "04-现代研究文献/historical_claims_audit_g9.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
REGISTRY = "11-元数据接口/09-文件夹数据库索引/raw-locator-registry.tsv"
BATCH = "t303-g9-20261207"
CRITERIA_VER = "criteria_v0_20261206"
WRITE_BATCH = 2000


def norm(s):
    if s is None:
        return ""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", s)
    return s.strip()


def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def qi(name):
    return '"' + str(name).replace('"', '""') + '"'


def load_registry():
    reg = {}
    with open(REGISTRY, encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("source_db") and r.get("source_table"):
                reg[(r["source_db"], r["source_table"])] = r
    return reg


def main():
    with open(f"{BASE}/pilot_claim_ids.txt", encoding="utf-8") as fh:
        pilot = {x.strip() for x in fh if x.strip()}
    gdb = duckdb.connect(GROUP_DB, read_only=True)
    all_ids = [r[0] for r in gdb.execute("SELECT DISTINCT claim_id FROM slot_assignment_g9").fetchall()]
    gdb.close()
    ids = [c for c in all_ids if c not in pilot]
    ids_sql = ",".join("'" + c.replace("'", "''") + "'" for c in ids)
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
    con.close()
    cols = ["claim_id", "evidence_id", "quote", "source_id", "source_db", "source_table",
            "local_pk", "text_column", "text_hash", "locator_kind", "local_path"]
    records = [dict(zip(cols, r)) for r in rows]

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
                texpr = f"CAST({qi(textcol)} AS VARCHAR)"
            if not lp:
                cache[key] = (None, "NO_PATH")
                return cache[key]
            if lp not in local_cons:
                local_cons[lp] = duckdb.connect(lp, read_only=True)
            sql = (
                f"SELECT {texpr} FROM {qi(table)} "
                f"WHERE regexp_replace(CAST({qi(idcol)} AS VARCHAR), '[[:space:]]', '', 'g') = ?"
            )
            pk = re.sub(r"\s+", "", str(rec["local_pk"] or ""))
            got = local_cons[lp].execute(sql, [pk]).fetchall()
            if not got:
                cache[key] = (None, "ROW_NOT_FOUND")
            else:
                cache[key] = (got[0][0], None)
        except Exception as exc:
            cache[key] = (None, f"LOCAL_ERROR:{type(exc).__name__}")
        return cache[key]

    diffs = []
    tally = Counter()
    for rec in records:
        quote = rec["quote"]
        quote_len = len(quote) if quote else 0
        lk = rec["locator_kind"] or "external_pending"
        if not rec["source_id"]:
            # 无 raw_source 行（孤儿 evidence）：source_id 为 NOT NULL，不入对账表，
            # 记 NO_SOURCE 供 quarantine／008-12 归口
            tally["NO_SOURCE"] += 1
            continue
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
    with open(f"{BASE}/reconciliation_g9_scale.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols_out) + "\n")
        for d in diffs:
            fh.write("\t".join(str(d.get(c, "")) for c in cols_out) + "\n")

    def q(s):
        return "NULL" if s in ("", None) else "'" + str(s).replace("'", "''") + "'"

    vals = []
    for d in diffs:
        hm = d["hash_match"]
        hm_sql = "NULL" if hm == "" or hm == "NULL" else ("TRUE" if hm is True else "FALSE")
        vals.append("(" + ",".join([
            q(d["claim_id"]), q(d["evidence_id"]), q(d["source_id"]), q(d["locator_kind"]),
            q(d["quote_hash"]), q(d["source_hash"]), hm_sql, q(d["diff_class"]),
            str(d["quote_len"]), q(CRITERIA_VER), q(BATCH), "current_timestamp",
        ]) + ")")
    parts = ["-- 008-9 T303 放量差异行（" + str(len(vals)) + " 行）\n", "BEGIN TRANSACTION;\n",
             f"DELETE FROM source_reconciliation_g9 WHERE batch='{BATCH}';\n"]
    for i in range(0, len(vals), WRITE_BATCH):
        parts.append(
            "INSERT INTO source_reconciliation_g9 "
            "(claim_id,evidence_id,source_id,locator_kind,quote_hash,source_hash,"
            "hash_match,diff_class,quote_len,criteria_ver,batch,checked_at) VALUES\n"
            + ",\n".join(vals[i:i + WRITE_BATCH]) + ";\n"
        )
    parts.append("COMMIT;\n")
    with open(f"{BASE}/insert_reconciliation_g9_scale.sql", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(parts))

    summary = {
        "batch": BATCH,
        "claims_excluded_pilot": len(pilot),
        "claims_checked": len(ids),
        "checked_evidence": len(records),
        "distinct_sources": len({r["source_id"] for r in records}),
        "tally": dict(sorted(tally.items())),
        "diff_rows": len(diffs),
        "note": "diff_class 无 MATCH 值：一致行只计数，不入表（U-07）",
    }
    with open(f"{BASE}/reconciliation_scale_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
