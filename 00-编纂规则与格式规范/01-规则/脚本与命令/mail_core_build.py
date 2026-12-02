"""E-1 W3：邮件族 Parquet→core 合并库派生链（唯一写者，可重跑）。

用法：
  python mail_core_build.py --family freebsd [--parity-core <core>]
  python mail_core_build.py --family netbsd|linux [--apply]
纪律：默认 dry-run；--apply 前目标必须不存在（拒绝覆盖）；失败即停，不删源；
写新库前由调用方跑 `dbtool audit guard` 与专项备份。
merged 族（OpenBSD／DragonFly／other-bsd／usenet）的升级不走本链（E-3 另办）。
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"

# family: (kind, source, family_home, core_name)
FAMILIES: dict[str, tuple[str, pathlib.Path, pathlib.Path, str | None]] = {
    "freebsd": ("shards", MAIL / "01-freebsd" / "db", MAIL / "01-freebsd", "freebsd_mail_core.duckdb"),
    "netbsd": ("shards", MAIL / "02-netbsd" / "db", MAIL / "02-netbsd", "netbsd_mail_core.duckdb"),
    "openbsd": ("merged", MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb", MAIL / "03-openbsd", None),
    "dragonfly": ("merged", MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb", MAIL / "04-dragonfly", None),
    "other-bsd": ("merged", MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb", MAIL / "06-other-bsd", None),
    "usenet": ("merged", MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb", MAIL / "07-usenet", None),
    "linux": ("dirs", MAIL / "05-linux-kernel" / "db", MAIL / "05-linux-kernel", "linux_mail_core.duckdb"),
}
EXCLUDE_LINUX = {"linux-mail-core-figures.duckdb", "linux-mail-keyword-hits.duckdb"}

# 目标 messages 除 id 外的 23 列（list_id 与 shard_row_id 首列，source_repo 末列）
MESSAGE_COLS = [
    "message_id", "in_reply_to", "thread_refs", "subject", "from_name", "from_email",
    "to_text", "cc_text", "date", "year", "month", "body", "body_html", "raw_headers",
    "source_file", "source_offset", "archive_url", "msg_hash", "date_local", "quality_flag",
]
PARQUET_COLS = ["list_id", "shard_row_id"] + MESSAGE_COLS + ["source_repo"]


def discover(family: str) -> list[pathlib.Path]:
    kind, src, _home, _core = FAMILIES[family]
    if kind == "merged":
        return [src] if src.is_file() else []
    files = sorted(src.glob("*.duckdb"))
    if family == "linux":
        files = [f for f in files if f.name not in EXCLUDE_LINUX]
    return files


def plan(family: str, con: duckdb.DuckDBPyConnection) -> dict:
    files = discover(family)
    if not files:
        raise SystemExit(f"[{family}] 源库为空：{FAMILIES[family][1]}")
    rows: list[dict] = []
    lists: dict[str, dict] = {}
    for f in files:
        con.execute("ATTACH ? AS t (READ_ONLY)", [str(f)])
        try:
            has_lists = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0] >= 0
            con.execute("SELECT 1 FROM t.lists LIMIT 1").fetchall()
        except Exception:  # noqa: BLE001
            has_lists = False
        msg_rows = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0]
        if has_lists:
            for list_id, list_name in con.execute("SELECT list_id, list_name FROM t.lists").fetchall():
                lists.setdefault(list_name, {"src_ids": [], "msg_rows": 0})
                lists[list_name]["src_ids"].append(f"{f.stem}:{list_id}")
        con.execute("DETACH t")
        rows.append({"file": str(f), "msg_rows": msg_rows, "has_lists": has_lists})
    ordered = sorted(lists.keys())
    mapping = {name: i + 1 for i, name in enumerate(ordered)}
    no_lists = [r for r in rows if not r["has_lists"]]
    for r in no_lists:
        mapping[f"(no_lists):{pathlib.Path(r['file']).stem}"] = len(mapping) + 1
    return {"family": family, "files": rows, "lists": mapping,
            "total_rows": sum(r["msg_rows"] for r in rows), "no_lists": len(no_lists)}


def print_plan(p: dict) -> None:
    print(f"[{p['family']}] 源库 {len(p['files'])} 个，messages 合计 {p['total_rows']} 行")
    print(f"  lists 全局 {len(p['lists'])} 个（按 list_name 排序重分配 list_id 1..{len(p['lists'])}）；无 lists 库 {p['no_lists']} 个")
    for r in p["files"][:5]:
        print(f"    {pathlib.Path(r['file']).name}: {r['msg_rows']} 行" + ("" if r["has_lists"] else "（无 lists 表）"))
    if len(p["files"]) > 5:
        print(f"    ... 另 {len(p['files']) - 5} 库")


def parity(con: duckdb.DuckDBPyConnection, p: dict, core: pathlib.Path) -> int:
    con.execute("ATTACH ? AS c (READ_ONLY)", [str(core)])
    core_lists = dict(con.execute("SELECT list_name, list_id FROM c.lists").fetchall())
    core_n = con.execute("SELECT COUNT(*) FROM c.messages").fetchone()[0]
    con.execute("DETACH c")
    bad = 0
    if core_lists != p["lists"]:
        bad += 1
        diff = {k: (p["lists"].get(k), core_lists.get(k)) for k in set(p["lists"]) | set(core_lists)
                if p["lists"].get(k) != core_lists.get(k)}
        print(f"  [FAIL] lists 映射不一致 {len(diff)} 项，样例：{list(diff.items())[:5]}")
    else:
        print(f"  [PASS] lists 映射 {len(p['lists'])} 项逐项一致")
    if core_n != p["total_rows"]:
        bad += 1
        print(f"  [FAIL] 行数：计划 {p['total_rows']} vs core {core_n}")
    else:
        print(f"  [PASS] 行数守恒 {p['total_rows']}")
    return 0 if bad == 0 else 1


def select_expr(family: str, file_path: pathlib.Path, has_lists: bool, list_id: int | None) -> str:
    cols = [f'm."{c}"' for c in MESSAGE_COLS]
    if family == "linux":
        src_repo = f"'{family}'"
    else:
        src_repo = "m.source_repo"
    lid = "l.list_id" if has_lists else str(list_id)
    join = " JOIN t.lists l ON m.list_id = l.list_id" if has_lists else ""
    return (
        f"SELECT {lid} AS list_id, CAST(m.id AS VARCHAR) AS shard_row_id, "
        + ", ".join(cols)
        + f", {src_repo} AS source_repo FROM t.messages m{join}"
    )


def apply_family(family: str, con: duckdb.DuckDBPyConnection, p: dict) -> None:
    kind, _src, home, core_name = FAMILIES[family]
    if kind == "merged":
        raise SystemExit(f"[{family}] merged 库升级不走派生链（E-3 另办）")
    core = home / core_name  # type: ignore[operator]
    parquet = home / "parquet"
    stage = home / "parquet_stage"
    for path in (core, parquet, stage):
        if path.exists():
            raise SystemExit(f"[{family}] 目标已存在，拒绝覆盖：{path}")
    stage.mkdir(parents=True)
    t0 = time.time()
    for r in p["files"]:
        f = pathlib.Path(r["file"])
        con.execute("ATTACH ? AS t (READ_ONLY)", [str(f)])
        lid = p["lists"].get(f"(no_lists):{f.stem}") if not r["has_lists"] else None
        sel = select_expr(family, f, r["has_lists"], lid)
        out = stage / (f.stem + ".parquet")
        con.execute(f"COPY ({sel}) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)", [str(out)])
        con.execute("DETACH t")
    stage_glob = (stage / "*.parquet").as_posix()
    con.execute(
        'COPY (SELECT * FROM read_parquet(?)) TO ? (FORMAT PARQUET, COMPRESSION ZSTD,'
        ' PARTITION_BY (list_id, "year"), OVERWRITE_OR_IGNORE)',
        [stage_glob, str(parquet)],
    )
    con.execute("ATTACH ? AS c", [str(core)])
    con.execute(
        "CREATE TABLE c.lists(list_id BIGINT PRIMARY KEY, list_name VARCHAR NOT NULL,"
        " project VARCHAR, list_address VARCHAR, category VARCHAR, active VARCHAR,"
        " first_year VARCHAR, last_year VARCHAR, message_count BIGINT, source_type VARCHAR,"
        " archive_url VARCHAR, status VARCHAR, note VARCHAR, shard_file VARCHAR)"
    )
    con.execute(
        "CREATE TABLE c.messages(id BIGINT PRIMARY KEY, list_id BIGINT NOT NULL,"
        " shard_row_id VARCHAR NOT NULL, message_id VARCHAR, in_reply_to VARCHAR,"
        " thread_refs VARCHAR, subject VARCHAR, from_name VARCHAR, from_email VARCHAR,"
        " to_text VARCHAR, cc_text VARCHAR, date VARCHAR, \"year\" VARCHAR, \"month\" VARCHAR,"
        " body VARCHAR, body_html VARCHAR, raw_headers VARCHAR, source_file VARCHAR,"
        " source_offset VARCHAR, archive_url VARCHAR, msg_hash VARCHAR, date_local VARCHAR,"
        " quality_flag VARCHAR, source_repo VARCHAR, UNIQUE(message_id, list_id),"
        " FOREIGN KEY (list_id) REFERENCES lists(list_id))"
    )
    con.executemany(
        "INSERT INTO c.lists(list_id, list_name, shard_file) VALUES (?, ?, '')",
        [(lid, name) for name, lid in p["lists"].items()],
    )
    con.execute(
        "INSERT INTO c.messages"
        " SELECT row_number() OVER (ORDER BY list_id, shard_row_id) AS id, * FROM read_parquet(?)",
        [str(parquet / "**" / "*.parquet")],
    )
    con.execute("DETACH c")
    for f in stage.glob("*.parquet"):
        f.unlink()
    stage.rmdir()
    print(f"  [{family}] core 完成：{core}（{time.time() - t0:.1f}s）")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True, choices=sorted(FAMILIES))
    ap.add_argument("--apply", action="store_true", help="写盘（默认 dry-run）")
    ap.add_argument("--parity-core", help="dry-run 时与已建 core 做 parity 对比")
    args = ap.parse_args()
    con = duckdb.connect(":memory:")
    p = plan(args.family, con)
    print_plan(p)
    _kind, _src, home, core_name = FAMILIES[args.family]
    core = (home / core_name) if core_name else None  # type: ignore[operator]
    parquet = (home / "parquet") if FAMILIES[args.family][0] != "merged" else None  # type: ignore[operator]
    if core is not None:
        print(f"  目标 core: {core}（{'已存在-拒绝覆盖' if core.exists() else '不存在-可写'}）")
    if parquet is not None:
        print(f"  Parquet 目录: {parquet}（{'已存在-拒绝覆盖' if parquet.exists() else '不存在-可写'}）")
    if args.parity_core:
        rc = parity(con, p, pathlib.Path(args.parity_core))
        con.close()
        sys.exit(rc)
    if args.apply:
        apply_family(args.family, con, p)
    con.close()


if __name__ == "__main__":
    main()
