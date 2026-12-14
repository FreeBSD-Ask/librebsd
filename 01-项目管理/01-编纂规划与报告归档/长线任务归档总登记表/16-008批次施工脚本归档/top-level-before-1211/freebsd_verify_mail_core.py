#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FreeBSD mail_core 验收（只读）。

判据（007-D 台账 §2.6 ④）：
1. messages 行数 = 140 分片之和 2 320 600。
2. PK(id) 唯一且非空；UNIQUE(message_id, list_id) 0 重复。
3. FK(messages.list_id -> lists.list_id) 0 孤儿。
4. lists 140 行、list_name 唯一。
5. Parquet 各 list_id 分区行数 = 对应分片行数。
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path("03-原始史料库/11-邮件列表史料/01-freebsd")
DB_DIR = ROOT / "db"
PARQUET = ROOT / "parquet"
DB = ROOT / "freebsd_mail_core.duckdb"

EXPECTED = 2320600
fails = []


def chk(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    if not ok:
        fails.append(name)


def main() -> int:
    if not DB.exists():
        print("mail_core 不存在", file=sys.stderr)
        return 2
    con = duckdb.connect(str(DB), read_only=True)
    try:
        n = con.execute("SELECT count(*) FROM messages").fetchone()[0]
        chk("messages 行数守恒", n == EXPECTED, f"{n} / {EXPECTED}")

        pk_dup = con.execute(
            "SELECT count(*) FROM (SELECT id FROM messages GROUP BY 1 HAVING count(*)>1)"
        ).fetchone()[0]
        pk_null = con.execute("SELECT count(*) FROM messages WHERE id IS NULL").fetchone()[0]
        chk("PK(id) 唯一", pk_dup == 0, f"dup={pk_dup}")
        chk("PK(id) 非空", pk_null == 0, f"null={pk_null}")

        uq = con.execute(
            """SELECT count(*) FROM (
                 SELECT message_id, list_id FROM messages
                 GROUP BY 1,2 HAVING count(*)>1)"""
        ).fetchone()[0]
        chk("UNIQUE(message_id,list_id)", uq == 0, f"dup={uq}")

        orphan = con.execute(
            """SELECT count(*) FROM messages m
               WHERE NOT EXISTS (SELECT 1 FROM lists l WHERE l.list_id=m.list_id)"""
        ).fetchone()[0]
        chk("FK 0 孤儿", orphan == 0, f"orphan={orphan}")

        nl = con.execute("SELECT count(*) FROM lists").fetchone()[0]
        nln = con.execute("SELECT count(DISTINCT list_name) FROM lists").fetchone()[0]
        chk("lists=140", nl == 140, f"{nl}")
        chk("list_name 唯一", nln == nl, f"{nln}/{nl}")

        # Parquet 回查
        pq_total = 0
        pq_bad = 0
        for row in con.execute("SELECT list_id, shard_file FROM lists ORDER BY list_id").fetchall():
            gid, shard = row
            src = DB_DIR / shard
            c2 = duckdb.connect(str(src), read_only=True)
            try:
                src_n = c2.execute("SELECT count(*) FROM messages").fetchone()[0]
            finally:
                c2.close()
            pat = (PARQUET / f"list_id={gid}" / "**" / "*.parquet").as_posix()
            try:
                pq_n = con.execute(
                    f"SELECT count(*) FROM read_parquet('{pat}', hive_partitioning=false)"
                ).fetchone()[0]
            except Exception as e:  # noqa: BLE001
                pq_n = -1
                print(f"  parquet read error list_id={gid}: {e}")
            if pq_n != src_n:
                pq_bad += 1
                print(f"  PQ MISMATCH list_id={gid} shard={shard} parquet={pq_n} src={src_n}")
            pq_total += max(pq_n, 0)
        chk("Parquet 各分区行数=分片", pq_bad == 0, f"bad={pq_bad}")
        chk("Parquet 总行数守恒", pq_total == EXPECTED, f"{pq_total} / {EXPECTED}")
    finally:
        con.close()

    print(f"#RESULT {'PASS' if not fails else 'FAIL:' + ','.join(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
