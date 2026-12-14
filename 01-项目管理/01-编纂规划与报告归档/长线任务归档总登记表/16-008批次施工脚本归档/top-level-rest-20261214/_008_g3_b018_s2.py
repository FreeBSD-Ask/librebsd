# -*- coding: utf-8 -*-
"""008-3 V16 b018 S2：登记 glibc / binutils 官方页两条 reference。"""
import hashlib
import io
import sys

import duckdb

DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = "2026-12-12"

REFS = [
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_glibc_official_webref.md",
        "filename": "2026_glibc_official_webref.md",
        "title": "The GNU C Library - 官方项目页",
        "author": "GNU C Library project",
        "url": "https://sourceware.org/glibc/",
        "bib": "GNU C LIBRARY PROJECT. The GNU C Library[EB/OL]. [2026-12-12]. https://sourceware.org/glibc/.",
    },
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_binutils_official_webref.md",
        "filename": "2026_binutils_official_webref.md",
        "title": "GNU Binutils - 官方项目页",
        "author": "GNU Binutils project",
        "url": "https://sourceware.org/binutils/",
        "bib": "GNU BINUTILS PROJECT. GNU Binutils[EB/OL]. [2026-12-12]. https://sourceware.org/binutils/.",
    },
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(REFS))
        return 0
    con = duckdb.connect(DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute("SELECT MAX(CAST(id AS INTEGER)) FROM \"reference\"").fetchone()[0]
            out = []
            for r in REFS:
                m += 1
                rid = str(m)
                data = io.open(r["path"], "rb").read()
                con.execute(
                    "INSERT INTO \"reference\" (id,file_path,filename,format,title,author,year,"
                    "language,file_size,sha256,bibliography_entry,source_url,download_date,"
                    "status,created_at,updated_at,source_tier) VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [rid, r["path"], r["filename"], "md", r["title"], r["author"], 2026,
                     "en", len(data), hashlib.sha256(data).hexdigest(), r["bib"], r["url"],
                     NOW, "kaoju_new", NOW, NOW, "primary"],
                )
                out.append((rid, r["title"]))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for rid, t in out:
        print(f"ref{rid}\t{t}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
