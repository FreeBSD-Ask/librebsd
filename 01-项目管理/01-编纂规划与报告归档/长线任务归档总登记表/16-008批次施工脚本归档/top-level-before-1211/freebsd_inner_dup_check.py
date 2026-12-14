#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查每个 FreeBSD 分片内部 message_id 重复（重映射后 UNIQUE 的前置）。

只读；输出有重复的库与重复组数/多余行数。
"""
import sys
from pathlib import Path

import duckdb

DB_DIR = Path("03-原始史料库/11-邮件列表史料/01-freebsd/db")


def main() -> int:
    files = sorted(DB_DIR.glob("*.duckdb"))
    bad = 0
    for f in files:
        con = duckdb.connect(str(f), read_only=True)
        try:
            groups, extra = con.execute(
                """SELECT count(*), coalesce(sum(n-1),0) FROM (
                     SELECT message_id, count(*) n FROM messages
                     GROUP BY 1 HAVING count(*)>1)"""
            ).fetchone()
        finally:
            con.close()
        if groups:
            bad += 1
            print(f"{f.name}\tdup_groups={groups}\textra_rows={extra}")
    print(f"#shards={len(files)} shards_with_inner_dup={bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
