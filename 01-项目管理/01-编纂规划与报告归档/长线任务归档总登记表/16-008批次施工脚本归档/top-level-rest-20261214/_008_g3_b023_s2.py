# -*- coding: utf-8 -*-
"""008-3 V64 b023 S2：登记 FreeBSD Foundation about / partnership 两页。"""
import hashlib
import io
import sys

import duckdb

DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = "2026-12-12"
REFS = [
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_about_webref.md",
        "title": "About the Foundation - FreeBSD Foundation 官方页",
        "url": "https://freebsdfoundation.org/about-us/about-the-foundation/",
        "bib": ("FREEBSD FOUNDATION. About the Foundation[EB/OL]. [2026-12-12]. "
                "https://freebsdfoundation.org/about-us/about-the-foundation/."),
    },
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_partnership_webref.md",
        "title": "FreeBSD Foundation Partnership Program - 官方页",
        "url": "https://freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/",
        "bib": ("FREEBSD FOUNDATION. FreeBSD Foundation Partnership Program[EB/OL]. [2026-12-12]. "
                "https://freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/."),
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
                data = io.open(r["path"], "rb").read()
                con.execute(
                    "INSERT INTO \"reference\" (id,file_path,filename,format,title,author,year,"
                    "language,file_size,sha256,bibliography_entry,source_url,download_date,"
                    "status,created_at,updated_at,source_tier) VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [str(m), r["path"], r["path"].split("/")[-1], "md", r["title"],
                     "FreeBSD Foundation", 2026, "en", len(data),
                     hashlib.sha256(data).hexdigest(), r["bib"], r["url"], NOW, "kaoju_new",
                     NOW, NOW, "primary"],
                )
                out.append((str(m), r["title"]))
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