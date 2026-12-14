"""E-1 W1-2：邮件族全量清点（2026-12-02）。

用途：对七族邮件库逐库只读清点，产出 TSV（行数、重复键、约束现状）。
口径：`ATTACH ... (READ_ONLY)`；重复键按库内 (message_id,list_id) 分组。
"""
from __future__ import annotations

import io
import pathlib
import re

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
OUT = ROOT / "01-项目管理" / "01-编纂规划与报告归档" / "007-E-1-mail-census-20261202.tsv"

FAMILIES = {
    "freebsd": MAIL / "01-freebsd" / "db",
    "netbsd": MAIL / "02-netbsd" / "db",
    "openbsd": MAIL / "03-openbsd" / "duckdb",
    "dragonfly": MAIL / "04-dragonfly" / "duckdb",
    "linux": MAIL / "05-linux-kernel" / "db",
    "other-bsd": MAIL / "06-other-bsd" / "duckdb",
    "usenet": MAIL / "07-usenet" / "duckdb",
}
EXCLUDE = {"_list_cache.json"}


def census_one(con: duckdb.DuckDBPyConnection, db: pathlib.Path) -> dict:
    rel = db.relative_to(ROOT).as_posix()
    try:
        con.execute("ATTACH ? AS t (READ_ONLY)", [str(db)])
    except Exception as e:  # noqa: BLE001
        return dict(rel=rel, path=rel, file=db.name, lists="", rows="", dup_lid="", dup_mid="", cons="", nulls="",
                    err="attach_fail: " + str(e).replace("\n", " ").replace("\t", " ")[:120])
    # 先判 lists 是否存在；systemd-devel 等单列表库无 lists 表
    has_lists = True
    try:
        con.execute("SELECT COUNT(*) FROM t.lists").fetchone()
    except Exception:  # noqa: BLE001
        has_lists = False
    try:
        info = con.execute(
            ("SELECT (SELECT COUNT(*) FROM t.lists) AS lists_rows,"
             " (SELECT COUNT(*) FROM t.messages) AS msg_rows,"
             " (SELECT COUNT(*) FROM (SELECT message_id,list_id FROM t.messages GROUP BY 1,2 HAVING COUNT(*)>1)) AS dup_mid_lid,"
             " (SELECT COUNT(*) FROM (SELECT message_id FROM t.messages GROUP BY 1 HAVING COUNT(*)>1)) AS dup_mid_only,"
             " (SELECT COALESCE(string_agg(table_name || ':' || constraint_type, ','), '(none)') FROM duckdb_constraints() WHERE database_name='t' AND schema_name='main') AS constraints,"
             " (SELECT COUNT(*) FROM t.messages WHERE message_id IS NULL OR list_id IS NULL) AS null_mid_lid"
             ) if has_lists else
            ("SELECT '(no_lists)' AS lists_rows,"
             " (SELECT COUNT(*) FROM t.messages) AS msg_rows,"
             " '(no_lists)' AS dup_mid_lid,"
             " (SELECT COUNT(*) FROM (SELECT message_id FROM t.messages GROUP BY 1 HAVING COUNT(*)>1)) AS dup_mid_only,"
             " (SELECT COALESCE(string_agg(table_name || ':' || constraint_type, ','), '(none)') FROM duckdb_constraints() WHERE database_name='t' AND schema_name='main') AS constraints,"
             " (SELECT COUNT(*) FROM t.messages WHERE message_id IS NULL) AS null_mid_lid"
             )
        ).fetchone()
        con.execute("DETACH t")
        return dict(rel=rel, path=rel, file=db.name, lists=info[0], rows=info[1], dup_lid=info[2], dup_mid=info[3],
                    cons=info[4], nulls=info[5], err="")
    except Exception as e:  # noqa: BLE001
        try:
            con.execute("DETACH t")
        except Exception:
            pass
        return dict(rel=rel, path=rel, file=db.name, lists="", rows="", dup_lid="", dup_mid="", cons="", nulls="", err=str(e).replace("\n", " ").replace("\t", " ")[:160])


def main() -> None:
    con = duckdb.connect(":memory:")
    rows: list[dict] = []
    for fam, d in FAMILIES.items():
        if not d.is_dir():
            print(f"族目录不存在：{fam} {d}")
            continue
        for f in sorted(d.glob("*.duckdb")):
            if f.name in EXCLUDE:
                continue
            r = census_one(con, f)
            r["family"] = fam
            rows.append(r)
    con.close()
    io.open(
        OUT,
        "w",
        encoding="utf-8",
        newline="\n",
    ).write(
        "family\tfile\tpath\tmsg_rows\tlists_rows\tdup_msg_id_list_id\tdup_msg_id\tconstraints\tnull_mid_or_lid\terr\n"
        + "".join(
            "\t".join(
                str(r.get(k, "")).replace("\r", " ").replace("\n", " ").replace("\t", " ")
                for k in ("family", "file", "path", "rows", "lists", "dup_lid", "dup_mid", "cons", "nulls", "err")
            ) + "\n"
            for r in rows
        )
    )
    fam_sum: dict[str, int] = {}
    for r in rows:
        fam_sum[r["family"]] = fam_sum.get(r["family"], 0) + (int(r["rows"]) if str(r["rows"]).isdigit() else 0)
    print(f"清点 {len(rows)} 库；族合计行数：{fam_sum}；输出 {OUT}")
    _ = re  # 备用


if __name__ == "__main__":
    main()
