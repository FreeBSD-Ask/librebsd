# -*- coding: utf-8 -*-
"""008-7 · T302 疑库归卷与四态草稿：旧 24 卷经 mapping.duckdb（卷名＋章名）映射到 dg7 卷。
本批只处理可映射子集；全 RETAIN（保守：v0 resolved 未经 FR-018 重评，不判 CLOSE）。
未映射与非旧卷路径留 T304。缺省 dry-run；--apply 写组库 doubt_review_008_g7。
"""
import argparse
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
GDB = ROOT / "04-现代研究文献" / "historical_claims_audit_g7.duckdb"
MAPPING = ROOT / "05-卷册大纲" / "映射" / "mapping.duckdb"
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
DOUBTS = ROOT / "04-现代研究文献" / "06-存疑数据库" / "doubts_standalone.duckdb"
BATCH = "008-7-t302-b006-20261207"
CRITERIA_VER = "criteria_v0_20261206"
DG7 = (3, 7, 23, 38, 41, 60, 62)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    con = duckdb.connect(str(MAPPING), read_only=True)
    con.execute(f"ATTACH '{AUDIT.as_posix()}' AS au (READ_ONLY)")
    con.execute(f"ATTACH '{DOUBTS.as_posix()}' AS db (READ_ONLY)")
    con.execute(
        """
        CREATE TEMP TABLE oldchap AS
        SELECT DISTINCT split_part(source_relpath,'/',2) AS volname,
               regexp_replace(split_part(source_relpath,'/',3), '^第[0-9]+章-', '') AS chapname,
               CAST(split_part(ts.path,'/',2) AS INT) AS newvol
        FROM mapping m
        JOIN au.target_set ts ON ts.target_uid = m.target_id
        WHERE m.target_id IS NOT NULL AND m.target_id <> '' AND ts.path <> ''
        """
    )
    con.execute(
        """
        CREATE TEMP TABLE dch AS
        SELECT id, outline_path, resolution_status, doubt_text,
               split_part(outline_path,'/',2) AS volname,
               regexp_replace(split_part(outline_path,'/',3), '^第[0-9]+章-', '') AS chapname
        FROM db.doubts_to_resolve
        WHERE outline_path IS NOT NULL AND outline_path LIKE '05-卷册大纲/第%卷-%/第%章-%'
        """
    )
    rows = con.execute(
        """
        SELECT d.id, d.outline_path, d.resolution_status, d.doubt_text, o.newvol
        FROM dch d JOIN oldchap o ON o.volname=d.volname AND o.chapname=d.chapname
        WHERE o.newvol IN (3,7,23,38,41,60,62)
        ORDER BY o.newvol, d.id
        """
    ).fetchall()
    unmapped = con.execute(
        "SELECT count(DISTINCT id) FROM dch d LEFT JOIN oldchap o "
        "ON o.volname=d.volname AND o.chapname=d.chapname WHERE o.newvol IS NULL"
    ).fetchone()[0]
    nonconf = con.execute(
        "SELECT count(*) FROM db.doubts_to_resolve WHERE outline_path IS NOT NULL "
        "AND outline_path NOT LIKE '05-卷册大纲/第%卷-%/第%章-%'"
    ).fetchone()[0]
    con.close()

    print(f"dg7 可映射 {len(rows)} 条；unmapped {unmapped}；非旧卷路径 {nonconf}")
    per_vol = {}
    for r in rows:
        per_vol[r[4]] = per_vol.get(r[4], 0) + 1
    print("分卷:", per_vol)
    print("状态:", {s: sum(1 for r in rows if r[2] == s) for s in {r[2] for r in rows}})

    out = ROOT / "script" / "008_7" / f"{BATCH}.tsv"
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("doubt_id\tvol\tresolution_status\tverdict\toutline_path\n")
        for r in rows:
            fh.write(f"{r[0]}\t{r[4]}\t{r[2]}\tRETAIN\t{r[1]}\n")
    print(f"明细 -> {out}")

    summary = {
        "batch": BATCH, "mapped": len(rows), "unmapped": unmapped,
        "non_conforming_paths": nonconf, "per_vol": per_vol,
        "verdict": {"RETAIN": len(rows)},
        "note": "v0 resolved 未经 FR-018 重评，保守全 RETAIN；旧章名→目标节未映射，留 T304",
    }
    with open(ROOT / "script" / "008_7" / f"{BATCH}_summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)

    if not args.apply:
        print("dry-run；加 --apply 写组库 doubt_review_008_g7")
        return
    con = duckdb.connect(str(GDB))
    con.execute("BEGIN")
    con.execute("DELETE FROM doubt_review_008_g7 WHERE batch=?", [BATCH])
    payload = []
    for r in rows:
        doubt_id, path, status, text, vol = r
        basis = f"旧路径归卷→V{vol:02d}；v0={status}，未经 FR-018 重评，保守保留；旧章名→目标节未映射（T304）"
        payload.append([doubt_id, "RETAIN", f"V-{vol:03}", basis, CRITERIA_VER, BATCH])
    con.executemany(
        """INSERT INTO doubt_review_008_g7
           (doubt_id,verdict,target_uid,basis,criteria_ver,batch,reviewed_at)
           VALUES (?,?,?,?,?,?,now())""",
        payload,
    )
    con.execute("COMMIT")
    n = con.execute("SELECT count(*) FROM doubt_review_008_g7 WHERE batch=?", [BATCH]).fetchone()[0]
    con.close()
    print(f"已写入 {n} 行 -> {GDB}")


if __name__ == "__main__":
    main()
