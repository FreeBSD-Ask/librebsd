"""008-9 T320 双库互指：把 T302 已复核疑点连到同卷 claim（doubt_claim_link_g9）。

契约见 specs/.../doubt-link-contract.md：link_basis ∈ claim_id/dual_marker_id/keyword_time；
键（doubt_id, claim_id, link_basis）；只写本组库。单评（ykla 2026-12-07 废除第二人工）。

规则（keyword_time）：
- 仅取已复核且 target_uid 非空的疑点（PLACE／RETAIN 有 host）。
- 候选 claim：slot_assignment_g9 中 target_uid 等于疑点 host（子节 SS- 或卷级 V-0xx）的行；
  卷级 host 时扩到其子节行。
- 命中＝疑点关键词（doubt_keywords 解析＋doubt_text 抽取的显著 ASCII 词）在 claim_text 出现；
  时间窗＝关键词里的四位数年与 claim time_start/date_display 年份交集（非必须，加分）。
- confidence = min(1, 0.30 + 0.12*keyword_hits + 0.10*time_hit)；每疑点取前 5 条。
输出：insert_doubt_claim_link_g9.sql；写库前后 guard-path。
"""

import csv
import json
import re
import sys
from collections import defaultdict

import duckdb

sys.path.insert(0, "script/_008_g9")
import judge_port as jp  # noqa: E402

BASE = "script/_008_g9"
GROUP_DB = "04-现代研究文献/historical_claims_audit_g9.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
BATCH = "t320-g9-20261207"
LINK_VER = "doubt-claim-link-v0-20261207"
MAX_PER_DOUBT = 5


def parse_years(s):
    return {int(y) for y in re.findall(r"(19|20)\d{2}", s or "")} | {
        int(m) for m in re.findall(r"\b((?:19|20)\d{2})\b", s or "")
    }


def sig_terms(text):
    out = set()
    for t in jp.extract_terms(text or ""):
        if t.isascii() and len(t) >= 4:
            out.add(t)
    return out


def main():
    gdb = duckdb.connect(GROUP_DB, read_only=True)
    reviewed = [
        (r[0], r[1], r[2], r[3], r[4])
        for r in gdb.execute(
            "SELECT doubt_id, verdict, target_uid, basis, batch FROM doubt_review_008_g9"
        ).fetchall()
    ]
    # 同卷 claim：按 target_uid 与卷前缀索引
    claims = [
        (r[0], r[1], r[2])
        for r in gdb.execute(
            "SELECT claim_id, target_uid, claim_id FROM slot_assignment_g9"
        ).fetchall()
    ]
    gdb.close()

    ddb = duckdb.connect(DOUBT_DB, read_only=True)
    dmeta = {r[0]: (r[1], r[2]) for r in ddb.execute(
        "SELECT id, coalesce(outline_path,''), coalesce(doubt_keywords,'') FROM doubts_to_resolve"
    ).fetchall()}
    ddb.close()

    # claim 文本（只读 claim 库）
    cdb = duckdb.connect(CLAIM_DB, read_only=True)
    ctext = {r[0]: (r[1] or "").lower() for r in cdb.execute(
        "SELECT claim_id, claim_text FROM claim"
    ).fetchall()}
    ctime = {r[0]: (r[1] or "") for r in cdb.execute(
        "SELECT claim_id, coalesce(date_display, coalesce(time_start,'')) FROM claim"
    ).fetchall()}
    cdb.close()

    by_uid = defaultdict(list)
    by_vol = defaultdict(list)
    for cid, tuid, _ in claims:
        by_uid[tuid].append(cid)
        if tuid.startswith("V-"):
            by_vol[tuid].append(cid)
        else:
            by_vol[f"V-{tuid.split('-')[1]}"].append(cid)

    vals = []
    links = 0
    for did, verdict, tuid, basis, batch in reviewed:
        if not tuid:
            continue
        path, kws = dmeta.get(did, ("", ""))
        try:
            kw_list = json.loads(kws) if kws.strip().startswith("[") else []
        except Exception:
            kw_list = []
        kset = {str(k).lower() for k in kw_list if len(str(k)) >= 3}
        kset |= sig_terms((kws or "") + " " + (path or ""))
        dyear = parse_years(kws) | parse_years(path)
        cand_claims = by_uid.get(tuid, []) + by_vol.get(tuid, [])
        cand_claims = list(dict.fromkeys(cand_claims))
        scored = []
        for cid in cand_claims:
            txt = ctext.get(cid, "")
            hits = sum(1 for k in kset if k and k in txt)
            if hits == 0:
                continue
            time_hit = 1 if (dyear & parse_years(ctime.get(cid, ""))) else 0
            conf = min(1.0, 0.30 + 0.12 * hits + 0.10 * time_hit)
            scored.append((conf, cid, hits, time_hit))
        scored.sort(key=lambda x: (-x[0], x[1]))
        for conf, cid, hits, time_hit in scored[:MAX_PER_DOUBT]:
            lb = f"keyword_time;kw={hits};time={time_hit};verdict={verdict}"
            vals.append("(" + ",".join([
                f"'{did}'", f"'{cid}'", "'keyword_time'", f"{conf:.3f}",
                f"'{LINK_VER}'", f"'{BATCH}'", "current_timestamp",
            ]) + ")")
            links += 1

    with open(f"{BASE}/insert_doubt_claim_link_g9.sql", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"-- 008-9 T320 双库互指（{len(vals)} 行）\n")
        fh.write("BEGIN TRANSACTION;\n")
        fh.write(f"DELETE FROM doubt_claim_link_g9 WHERE batch='{BATCH}';\n")
        if vals:
            fh.write(
                "INSERT INTO doubt_claim_link_g9 "
                "(doubt_id,claim_id,link_basis,confidence,link_ver,batch,linked_at) VALUES\n"
                + ",\n".join(vals) + ";\n"
            )
        fh.write("COMMIT;\n")
    print("links", links, "doubts_reviewed", len(reviewed))


if __name__ == "__main__":
    main()