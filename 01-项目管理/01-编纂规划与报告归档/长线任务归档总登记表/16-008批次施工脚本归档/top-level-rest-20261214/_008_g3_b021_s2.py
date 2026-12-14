# -*- coding: utf-8 -*-
"""008-3 V64 b021 S2：登记 FreeBSD Commit Bit and Project Resources Policy 一条 reference。"""
import hashlib
import io
import sys

import duckdb

DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = "2026-12-12"
PATH = "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_commit_bit_policy_webref.md"
TITLE = "Commit Bit and Project Resources Policy - FreeBSD 官方页"
URL = "https://www.freebsd.org/internal/resources/"
BIB = ("FREEBSD PROJECT. Commit Bit and Project Resources Policy[EB/OL]. "
       "[2026-12-12]. https://www.freebsd.org/internal/resources/.")


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]")
        return 0
    con = duckdb.connect(DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute("SELECT MAX(CAST(id AS INTEGER)) FROM \"reference\"").fetchone()[0]
            rid = str(m + 1)
            data = io.open(PATH, "rb").read()
            con.execute(
                "INSERT INTO \"reference\" (id,file_path,filename,format,title,author,year,"
                "language,file_size,sha256,bibliography_entry,source_url,download_date,"
                "status,created_at,updated_at,source_tier) VALUES "
                "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [rid, PATH, PATH.split("/")[-1], "md", TITLE, "FreeBSD Project", 2026,
                 "en", len(data), hashlib.sha256(data).hexdigest(), BIB, URL,
                 NOW, "kaoju_new", NOW, NOW, "primary"],
            )
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    print(f"ref{rid}\t{TITLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))