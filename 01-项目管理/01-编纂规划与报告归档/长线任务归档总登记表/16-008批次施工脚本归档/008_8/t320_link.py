"""008-8 T320 双库互指：把 T302 已复核疑点（RETAIN）连到同卷 claim（doubt_claim_link_g8）。

契约见 specs/008-claim-doubt-evidence-base/doubt-link-contract.md：
link_basis ∈ claim_id/dual_marker_id/keyword_time；键 (doubt_id, claim_id, link_basis)；
只写本组库。单评（ykla 2026-12-07 废除第二人工）。

移植自 008-9 t320_link.py，两处修正／适配：
- 卷归属不走 `V-<SS后缀>`（g9 该分支对 SS-0013145 恒失效），改用
  `05-卷册大纲/映射/targets.tsv` 的 vol_no 映射（SS/S/CH/V 各级通吃）。
- 关键词源：doubt_keywords 多为状态标注式截断短语（“待订正”“两说并陈”），
  整串匹配会撞泛词；改用 ASCII 内容词（≥4，含 doubt_text 抽取）＋年份交集，
  状态词与通用词入停用表。

规则（keyword_time）：
- 仅取 verdict='RETAIN' 且 target_uid 非空的疑点（open→需锚）。
- 候选 claim：slot_assignment_g8 中与疑点同卷（targets.tsv vol_no 相同）的行。
- confidence = min(1, 0.30 + 0.12*hits + 0.10*time_hit)；每疑点取前 5 条。
- 另有 2 条显式 claim_id 依据的强链接（疑点原文写明 claim_id），confidence 0.95。
输出：insert_doubt_claim_link_g8.sql；写库前后 guard-path。
"""

import json
import re
import sys
from collections import defaultdict

import duckdb

sys.path.insert(0, "script/008_8")
import pilot_score as ps  # noqa: E402

BASE = "script/008_8"
GROUP_DB = "04-现代研究文献/historical_claims_audit_g8.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
CLAIM_DB = "04-现代研究文献/historical_claims.duckdb"
TARGETS = "05-卷册大纲/映射/targets.tsv"
BATCH = "t320-g8-20261207"
LINK_VER = "doubt-claim-link-v0-20261207"
MAX_PER_DOUBT = 5
# 疑点正文写明 claim_id 的强链接（已核：两条 claim 均属 V-071，未入 T301 判集）
EXPLICIT = [(2904, "CL-RM-096954", 0.95), (2905, "CL-RM-079557", 0.95)]
# 通用词／状态词：单命中不构成链接
STOP = {
    "unix", "bsd", "freebsd", "netbsd", "openbsd", "darwin", "linux", "macos",
    "http", "https", "www", "html", "pdf", "data", "code", "note", "notes",
    "source", "batch", "test", "file", "files", "text", "link", "index",
    "html", "epub", "book", "page", "list", "time", "date", "open", "true",
    "false", "null", "with", "from", "that", "this", "have", "were", "was",
    "which", "their", "there", "been", "into", "than", "then", "when", "also",
}


def parse_years(s):
    return {int(y) for y in re.findall(r"(19|20)\d{2}", s or "")}


def sig_terms(text):
    out = set()
    for t in ps.extract_terms(text or ""):
        if t.isascii() and len(t) >= 4 and t not in STOP:
            out.add(t)
    return out


def load_vol_map(uids):
    m = {}
    with open(TARGETS, encoding="utf-8") as fh:
        header = fh.readline()
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) >= 4 and f[0] in uids and f[3]:
                m[f[0]] = "V-" + f[3].zfill(3)
    return m


def main():
    gdb = duckdb.connect(GROUP_DB, read_only=True)
    reviewed = [
        (r[0], r[1], r[2])
        for r in gdb.execute(
            "SELECT doubt_id, target_uid, batch FROM doubt_review_008_g8 WHERE verdict='RETAIN'"
        ).fetchall()
    ]
    claims = [
        (r[0], r[1])
        for r in gdb.execute(
            "SELECT claim_id, target_uid FROM slot_assignment_g8"
        ).fetchall()
    ]
    gdb.close()

    volmap = load_vol_map({u for _, u in claims})

    ddb = duckdb.connect(DOUBT_DB, read_only=True)
    dmeta = {str(r[0]): (r[1] or "", r[2] or "", r[3] or "") for r in ddb.execute(
        "SELECT id, coalesce(doubt_keywords,''), coalesce(doubt_text,''), coalesce(outline_path,'') "
        "FROM doubts_to_resolve"
    ).fetchall()}
    ddb.close()

    cdb = duckdb.connect(CLAIM_DB, read_only=True)
    ids_sql = ",".join("'" + c.replace("'", "''") + "'" for c, _ in claims)
    ctext = {}
    ctime = {}
    for cid, txt, tm in cdb.execute(
        f"SELECT claim_id, coalesce(claim_text,''), coalesce(date_display, coalesce(time_start,'')) "
        f"FROM claim WHERE claim_id IN ({ids_sql})"
    ).fetchall():
        ctext[cid] = txt.lower()
        ctime[cid] = tm or ""
    # 显式 claim_id 必须真实存在
    for _, cid, _ in EXPLICIT:
        got = cdb.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0]
        assert got == 1, f"explicit claim 不存在: {cid}"
    cdb.close()

    by_vol = defaultdict(list)
    for cid, tuid in claims:
        vol = volmap.get(tuid)
        if vol:
            by_vol[vol].append(cid)

    vals = []
    per_doubt = {}
    for did, tuid, _ in reviewed:
        kws, txt, path = dmeta.get(str(did), ("", "", ""))
        try:
            kw_list = json.loads(kws) if kws.strip().startswith("[") else []
        except Exception:
            kw_list = []
        raw = " ".join(str(k) for k in kw_list)
        kset = sig_terms(raw) | sig_terms(txt)
        dyear = parse_years(raw) | parse_years(txt) | parse_years(path)
        scored = []
        for cid in by_vol.get(tuid, []):
            ct = ctext.get(cid, "")
            matched = [k for k in kset if k and k in ct]
            hits = len(matched)
            if hits == 0:
                continue
            # 精度闸：单词泛命中（darpa／apple／late 等）噪声高，须多词或长词
            if hits < 2 and max(len(k) for k in matched) < 6:
                continue
            time_hit = 1 if (dyear & parse_years(ctime.get(cid, ""))) else 0
            conf = min(1.0, 0.30 + 0.12 * hits + 0.10 * time_hit)
            scored.append((conf, cid, hits, time_hit))
        scored.sort(key=lambda x: (-x[0], x[1]))
        for conf, cid, hits, time_hit in scored[:MAX_PER_DOUBT]:
            vals.append((did, cid, "keyword_time", conf))
            per_doubt[did] = per_doubt.get(did, 0) + 1
    for did, cid, conf in EXPLICIT:
        vals.append((did, cid, "claim_id", conf))

    # 同一 (doubt,claim) 若既有显式又有 keyword 命中，显式优先去重
    seen = set()
    dedup = []
    for v in vals:
        key = (v[0], v[1])
        if key in seen:
            continue
        seen.add(key)
        dedup.append(v)

    with open(f"{BASE}/insert_doubt_claim_link_g8.sql", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"-- 008-8 T320 双库互指（{len(dedup)} 行）｜批 {BATCH}\n")
        fh.write("ATTACH '04-现代研究文献/historical_claims_audit_g8.duckdb' AS g8;\n")
        fh.write("BEGIN TRANSACTION;\n")
        fh.write(f"DELETE FROM g8.doubt_claim_link_g8 WHERE batch='{BATCH}';\n")
        fh.write(
            "INSERT INTO g8.doubt_claim_link_g8 "
            "(doubt_id,claim_id,link_basis,confidence,link_ver,batch,linked_at)\n"
        )
        rows = []
        for did, cid, basis, conf in dedup:
            rows.append(
                "SELECT '%s','%s','%s',%.3f,'%s','%s',current_timestamp"
                % (did, cid, basis, conf, LINK_VER, BATCH)
            )
        fh.write("\nUNION ALL\n".join(rows) + ";\n")
        fh.write("COMMIT;\n")
        fh.write(
            "SELECT link_basis, count(*) n, count(DISTINCT doubt_id) nd, "
            "min(confidence) minc, max(confidence) maxc FROM g8.doubt_claim_link_g8 "
            f"WHERE batch='{BATCH}' GROUP BY 1;\n"
        )
    print("links", len(dedup), "doubts_reviewed", len(reviewed), "doubts_linked", len(per_doubt))


if __name__ == "__main__":
    main()
