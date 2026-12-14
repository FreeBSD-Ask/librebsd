#!/usr/bin/env python3
"""008-4 T303：为 db_text 邮件源批量生成 source_reconciliation 差异 SQL。

读取审库中本组 claim 的 source_db/local_path，逐个源库检查 messages 表；
能对账的生成 INSERT 块，不能的（无 messages 表/文件缺失）记入 skip 清单。
输出：script/_008_g3_pilot/t303_mail.sql 与 t303_skip.tsv。
"""
import os
import duckdb

ROOT = r"D:\librebsd"
AU = os.path.join(ROOT, "04-现代研究文献/historical_claims_audit.duckdb")
HC = os.path.join(ROOT, "04-现代研究文献/historical_claims.duckdb")
OUT_SQL = os.path.join(ROOT, "script/_008_g3_pilot/t303_mail.sql")
OUT_SKIP = os.path.join(ROOT, "script/_008_g3_pilot/t303_skip.tsv")

con = duckdb.connect(AU, read_only=True)
con.execute(f"ATTACH '{HC}' AS hc (READ_ONLY)")
rows = con.execute(
    """
    SELECT r.source_db, any_value(r.local_path) AS local_path, count(*) AS claims
    FROM slot_assignment_g4 s
    JOIN hc.claim_evidence ce ON ce.claim_id = s.claim_id
    JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
    JOIN hc.raw_source r ON r.source_id = e.source_id
    WHERE r.locator_kind = 'db_text'
    GROUP BY 1
    ORDER BY 3 DESC
    """
).fetchall()
con.close()

print(f"db_text 源库 {len(rows)} 个")
blocks = []
skips = []
for i, (db, local_path, claims) in enumerate(rows, 1):
    path = os.path.join(ROOT, local_path)
    if not os.path.isfile(path):
        skips.append((db, local_path, claims, "file_missing"))
        print(f"[skip] {db}: file_missing")
        continue
    try:
        c2 = duckdb.connect(path, read_only=True)
        tabs = {r[0] for r in c2.execute(
            "SELECT table_name FROM information_schema.tables").fetchall()}
        c2.close()
    except Exception as exc:  # noqa: BLE001
        skips.append((db, local_path, claims, f"open_fail:{exc}"))
        print(f"[skip] {db}: open_fail")
        continue
    if "messages" not in tabs:
        skips.append((db, local_path, claims, "no_messages_table"))
        print(f"[skip] {db}: no_messages_table")
        continue
    blocks.append(f"""
-- {db} ({claims} claims)
INSERT INTO source_reconciliation_g4
SELECT s.claim_id, e.evidence_id, r.source_id, 'db_text',
       CASE WHEN e.quote IS NOT NULL THEN sha256(e.quote) END,
       r.text_hash,
       (sha256(m.body) = r.text_hash),
       CASE WHEN sha256(m.body) <> r.text_hash THEN 'HASH_MISMATCH' ELSE 'QUOTE_ANOMALY' END,
       coalesce(length(e.quote), 0),
       'criteria_v0_20261206', 't303-g3-mail-20261206', current_timestamp
FROM slot_assignment_g4 s
JOIN hc.claim_evidence ce ON ce.claim_id = s.claim_id
JOIN hc.evidence e ON e.evidence_id = ce.evidence_id
JOIN hc.raw_source r ON r.source_id = e.source_id
JOIN "{db}".messages m ON CAST(m.id AS VARCHAR) = r.local_pk
WHERE r.source_db = '{db}'
  AND (sha256(m.body) <> r.text_hash
       OR NOT coalesce(contains(m.body, e.quote), false))
  AND NOT EXISTS (
      SELECT 1 FROM source_reconciliation_g4 x
      WHERE x.claim_id = s.claim_id AND x.evidence_id = e.evidence_id
  );
""")

attach = "\n".join(
    f'ATTACH \'{os.path.join(ROOT, p).replace(chr(92), "/")}\' AS "{d}" (READ_ONLY);'
    for d, p, _c in rows if d not in {s[0] for s in skips}
)
header = (
    "-- 008-4 T303 邮件源批量对账（自动生成）\n"
    "-- 批号 t303-g3-mail-20261206；只落差异（表无 OK 枚举）\n"
    + attach + "\n"
    + f"ATTACH '{HC}' AS hc (READ_ONLY);\n"
    + "BEGIN TRANSACTION;\n"
)
with open(OUT_SQL, "w", encoding="utf-8", newline="\n") as f:
    f.write(header + "".join(blocks) + "\nCOMMIT;\n")
with open(OUT_SKIP, "w", encoding="utf-8", newline="\n") as f:
    f.write("source_db\tlocal_path\tclaims\treason\n")
    for s in skips:
        f.write("\t".join(map(str, s)) + "\n")

print(f"生成 {len(blocks)} 个源库块；跳过 {len(skips)}；SQL={OUT_SQL}")
