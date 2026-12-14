#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FreeBSD 邮件分片 → Parquet 只读归档 + mail_core 合并库（方案 C，007 §4.3）。

派生链（本脚本为该链唯一写者，可重跑）：
  140 个分片库 -> parquet/list_id=<全局>/year=<year>/*.parquet
                -> freebsd_mail_core.duckdb（lists / messages）

全局 list_id 以 list_name 为自然键重分配（分片内 list_id 有撞号，不可沿用）；
messages 新 id 为 BIGINT 代理键，原分片 id 存 shard_row_id 溯源。

用法：
  python script/freebsd_build_mail_core.py --dry-run   # 只算映射与统计，不写盘
  python script/freebsd_build_mail_core.py --apply     # 导出 Parquet + 建合并库
"""
import argparse
import sys
from pathlib import Path

import duckdb

ROOT = Path("03-原始史料库/11-邮件列表史料/01-freebsd")
DB_DIR = ROOT / "db"
OUT_PARQUET = ROOT / "parquet"
OUT_DB = ROOT / "freebsd_mail_core.duckdb"

# 分片 messages 的 23 列（顺序即 information_schema 顺序）
MSG_COLS = [
    "id", "list_id", "message_id", "in_reply_to", "thread_refs", "subject",
    "from_name", "from_email", "to_text", "cc_text", "date", "year", "month",
    "body", "body_html", "raw_headers", "source_file", "source_offset",
    "archive_url", "msg_hash", "date_local", "quality_flag", "source_repo",
]
MSG_PAYLOAD = [c for c in MSG_COLS if c not in ("id", "list_id")]

LIST_COLS = [
    "list_id", "project", "list_name", "list_address", "category", "active",
    "first_year", "last_year", "message_count", "source_type", "archive_url",
    "status", "note",
]


def build_mapping(files):
    """读 140 分片 lists，按 list_name 排序分配全局 list_id。"""
    rows = []
    for f in files:
        con = duckdb.connect(str(f), read_only=True)
        try:
            r = con.execute("SELECT list_id, project, list_name, list_address, category, active, first_year, last_year, message_count, source_type, archive_url, status, note FROM lists").fetchall()
        finally:
            con.close()
        if len(r) != 1:
            raise RuntimeError(f"{f.name}: lists 行数 {len(r)} != 1")
        rows.append((f, dict(zip(LIST_COLS, r[0]))))

    names = [x[1]["list_name"] for x in rows]
    if len(set(names)) != len(names):
        dups = [n for n in set(names) if names.count(n) > 1]
        raise RuntimeError(f"list_name 不唯一: {dups}")

    rows.sort(key=lambda x: x[1]["list_name"])
    mapping = {}
    for gid, (f, d) in enumerate(rows, start=1):
        mapping[f.name] = (gid, d)
    return mapping


def dry_run(files, mapping):
    print(f"shards={len(files)} global_lists={len(mapping)}")
    total = 0
    null_year = 0
    for f in files:
        con = duckdb.connect(str(f), read_only=True)
        try:
            n = con.execute("SELECT count(*) FROM messages").fetchone()[0]
            ny = con.execute(
                "SELECT count(*) FROM messages WHERE year IS NULL OR year=''"
            ).fetchone()[0]
        finally:
            con.close()
        gid, d = mapping[f.name]
        total += n
        null_year += ny
        flag = "" if d["message_count"] in (None, "") or int(float(d["message_count"])) == n else " MSGCOUNT_MISMATCH"
        print(f"{gid:3d}\t{d['list_name']}\t{n}\t{ny}\t{f.name}{flag}")
    print(f"#TOTAL messages={total} null_year={null_year}")


def apply(files, mapping):
    OUT_PARQUET.mkdir(parents=True, exist_ok=True)
    if OUT_DB.exists():
        raise RuntimeError(f"目标已存在，拒绝覆盖：{OUT_DB}")

    con = duckdb.connect(str(OUT_DB))
    try:
        con.execute("SET memory_limit='8GB'")
        con.execute("SET threads=4")
        con.execute(
            """CREATE TABLE lists(
                list_id BIGINT PRIMARY KEY,
                list_name VARCHAR NOT NULL UNIQUE,
                project VARCHAR, list_address VARCHAR, category VARCHAR,
                active VARCHAR, first_year VARCHAR, last_year VARCHAR,
                message_count BIGINT, source_type VARCHAR, archive_url VARCHAR,
                status VARCHAR, note VARCHAR, shard_file VARCHAR NOT NULL)"""
        )
        con.execute(
            """CREATE TABLE messages(
                id BIGINT PRIMARY KEY,
                list_id BIGINT NOT NULL,
                shard_row_id VARCHAR NOT NULL,
                message_id VARCHAR, in_reply_to VARCHAR, thread_refs VARCHAR,
                subject VARCHAR, from_name VARCHAR, from_email VARCHAR,
                to_text VARCHAR, cc_text VARCHAR, date VARCHAR, year VARCHAR,
                month VARCHAR, body VARCHAR, body_html VARCHAR,
                raw_headers VARCHAR, source_file VARCHAR, source_offset VARCHAR,
                archive_url VARCHAR, msg_hash VARCHAR, date_local VARCHAR,
                quality_flag VARCHAR, source_repo VARCHAR,
                UNIQUE(message_id, list_id),
                FOREIGN KEY (list_id) REFERENCES lists(list_id))"""
        )

        total = 0
        for f in files:
            gid, d = mapping[f.name]
            con.execute(
                "INSERT INTO lists VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [
                    gid, d["list_name"], d["project"], d["list_address"],
                    d["category"], d["active"], d["first_year"], d["last_year"],
                    None, d["source_type"], d["archive_url"], d["status"],
                    d["note"], f.name,
                ],
            )
            # 先导入 messages（message_count 回填在验收阶段按实际写）
            # MSG_PAYLOAD 为固定常量列清单：内联字面量，避免 SQL 文本动态拼接
            select_cols = "message_id, in_reply_to, thread_refs, subject, from_name, from_email, to_text, cc_text, date, year, month, body, body_html, raw_headers, source_file, source_offset, archive_url, msg_hash, date_local, quality_flag, source_repo"
            con.execute("ATTACH ? AS shard (READ_ONLY)", [f.as_posix()])
            con.execute(
                f"""INSERT INTO messages
                    SELECT (SELECT coalesce(max(id),0) FROM messages)
                           + row_number() OVER (ORDER BY try_cast(id AS BIGINT), id) AS id,
                           ? AS list_id,
                           id AS shard_row_id,
                           {select_cols}
                    FROM shard.messages""",
                [gid],
            )
            n = con.execute(
                "SELECT count(*) FROM messages WHERE list_id=?", [gid]
            ).fetchone()[0]
            total += n
            con.execute("DETACH shard")

            # Parquet：该分片按 year 分区
            pd = OUT_PARQUET / f"list_id={gid}"
            con.execute("ATTACH ? AS shard (READ_ONLY)", [f.as_posix()])
            con.execute(
                """COPY (
                        SELECT ?, """ + select_cols + """, id AS shard_row_id
                        FROM shard.messages
                    ) TO ?
                    (FORMAT PARQUET, COMPRESSION ZSTD,
                     PARTITION_BY (year), OVERWRITE_OR_IGNORE)""",
                [gid, pd.as_posix()],
            )
            con.execute("DETACH shard")
            print(f"#done {gid:3d} {d['list_name']} rows={n}")
        print(f"#TOTAL inserted={total}")
    finally:
        con.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    files = sorted(DB_DIR.glob("*.duckdb"))
    if len(files) != 140:
        print(f"expected 140 shards, got {len(files)}", file=sys.stderr)
        return 2
    mapping = build_mapping(files)
    if args.dry_run:
        dry_run(files, mapping)
    else:
        apply(files, mapping)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
