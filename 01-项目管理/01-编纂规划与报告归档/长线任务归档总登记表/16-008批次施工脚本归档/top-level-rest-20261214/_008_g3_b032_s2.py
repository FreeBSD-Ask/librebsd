# -*- coding: utf-8 -*-
"""008-3 V64 b032 S2：登记基金会章程／组织大纲 PDF＋商标条款页。"""
import hashlib
import io
import sys

import duckdb

DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = "2026-12-13"
REFS = [
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_bylaws.pdf",
        "title": "The FreeBSD Foundation Bylaws (2015-12) - PDF",
        "url": "https://freebsdfoundation.org/wp-content/uploads/2015/12/FoundationBylaws-1.pdf",
        "bib": ("FREEBSD FOUNDATION. The FreeBSD Foundation By-Laws[PDF]. (2015-12)[2026-12-13]. "
                "https://freebsdfoundation.org/wp-content/uploads/2015/12/FoundationBylaws-1.pdf."),
        "fmt": "pdf",
    },
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_articles.pdf",
        "title": "Articles of Incorporation of The FreeBSD Foundation - PDF",
        "url": "https://freebsdfoundation.org/wp-content/uploads/2015/12/ArticlesofIncorporation-1.pdf",
        "bib": ("FREEBSD FOUNDATION. Articles of Incorporation[PDF]. (2015-12)[2026-12-13]. "
                "https://freebsdfoundation.org/wp-content/uploads/2015/12/ArticlesofIncorporation-1.pdf."),
        "fmt": "pdf",
    },
    {
        "path": "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_trademark_terms_webref.md",
        "title": "Trademark Usage Terms and Conditions - FreeBSD Foundation 官方页",
        "url": "https://freebsdfoundation.org/legal-documentation/trademark-usage-terms-and-conditions/",
        "bib": ("FREEBSD FOUNDATION. Trademark Usage Terms and Conditions[EB/OL]. (2026-12-13)[2026-12-13]. "
                "https://freebsdfoundation.org/legal-documentation/trademark-usage-terms-and-conditions/."),
        "fmt": "md",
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
                    [str(m), r["path"], r["path"].split("/")[-1], r["fmt"], r["title"],
                     "The FreeBSD Foundation", 2015, "en", len(data),
                     hashlib.sha256(data).hexdigest(), r["bib"], r["url"], NOW,
                     "kaoju_new", NOW, NOW, "primary"],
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