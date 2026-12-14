#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FreeBSD 邮件分片只读统计：行数、lists 行数、messages 列集一致性。

用途：方案 C（分片转 Parquet＋mail_core 合并库）FreeBSD 单族施工前的只读基线。
只读打开（read_only=True），不写任何库；输出 TSV 到 stdout。
"""
import sys
from pathlib import Path

import duckdb

DB_DIR = Path("03-原始史料库/11-邮件列表史料/01-freebsd/db")


def main() -> int:
    files = sorted(DB_DIR.glob("*.duckdb"))
    if not files:
        print("no shards found", file=sys.stderr)
        return 2

    base_cols = None
    base_name = None
    total_msgs = 0
    total_lists = 0
    print("shard\tmessages\tlists\tcols_ok\tfts_tables\tbytes")
    for f in files:
        size = f.stat().st_size
        con = duckdb.connect(str(f), read_only=True)
        try:
            n_msg = con.execute("SELECT count(*) FROM messages").fetchone()[0]
            n_list = con.execute("SELECT count(*) FROM lists").fetchone()[0]
            cols = tuple(
                r[0]
                for r in con.execute(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_name='messages' ORDER BY ordinal_position"
                ).fetchall()
            )
            fts = con.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_name IN ('dict','docs','fields','stats','stopwords','terms')"
            ).fetchone()[0]
        finally:
            con.close()

        if base_cols is None:
            base_cols, base_name = cols, f.name
        ok = "1" if cols == base_cols else "0"
        total_msgs += n_msg
        total_lists += n_list
        print(f"{f.name}\t{n_msg}\t{n_list}\t{ok}\t{fts}\t{size}")

    print(f"#TOTAL\tshards={len(files)}\tmessages={total_msgs}\tlists={total_lists}")
    print(f"#BASECOLS\t{base_name}\t{len(base_cols)} cols")
    print("#COLS\t" + "\t".join(base_cols))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
