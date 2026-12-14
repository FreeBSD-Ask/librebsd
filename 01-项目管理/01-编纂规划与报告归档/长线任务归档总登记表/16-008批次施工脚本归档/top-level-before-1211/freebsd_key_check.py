#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FreeBSD 邮件分片合并可行性只读核验。

检查三件事（只读，不写任何库）：
1. list_id 是否 140 库全局唯一（决定 mail_core.lists 主键）。
2. (message_id, list_id) 是否全局 0 重复（决定 UNIQUE 判据）。
3. message_id 跨 list 重复组数（交叉投递，保留而非去重）。
"""
import sys
from collections import Counter
from pathlib import Path

import duckdb

DB_DIR = Path("03-原始史料库/11-邮件列表史料/01-freebsd/db")


def main() -> int:
    files = sorted(DB_DIR.glob("*.duckdb"))
    if not files:
        print("no shards", file=sys.stderr)
        return 2

    list_seen = {}
    list_dups = []
    pair = Counter()
    msg_lists = {}
    total = 0

    for f in files:
        con = duckdb.connect(str(f), read_only=True)
        try:
            for lid, lname in con.execute("SELECT list_id, list_name FROM lists").fetchall():
                if lid in list_seen:
                    list_dups.append((lid, list_seen[lid], f.name))
                else:
                    list_seen[lid] = f.name
            rows = con.execute("SELECT message_id, list_id FROM messages").fetchall()
        finally:
            con.close()
        for mid, lid in rows:
            pair[(mid, lid)] += 1
            msg_lists.setdefault(mid, set()).add(lid)
        total += len(rows)
        print(f"#scanned {f.name} rows={len(rows)} done", file=sys.stderr)

    dup_pairs = [(k, v) for k, v in pair.items() if v > 1]
    cross = sum(1 for v in msg_lists.values() if len(v) > 1)

    print(f"shards={len(files)}")
    print(f"messages_total={total}")
    print(f"lists_total={sum(1 for _ in list_seen)}")
    print(f"list_id_dups={len(list_dups)}")
    for d in list_dups[:20]:
        print(f"  DUP list_id={d[0]} in {d[1]} and {d[2]}")
    print(f"message_id_list_id_dup_pairs={len(dup_pairs)}")
    for k, v in dup_pairs[:20]:
        print(f"  DUP pair list_id={k[1]} message_id={k[0][:70]} n={v}")
    print(f"distinct_message_id={len(msg_lists)}")
    print(f"message_id_cross_list_groups={cross}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
