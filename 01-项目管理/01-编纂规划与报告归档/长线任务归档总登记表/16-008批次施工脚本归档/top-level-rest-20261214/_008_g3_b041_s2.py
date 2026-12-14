# -*- coding: utf-8 -*-
"""008-3 V64 b041 S2：登记 OpenBSD Foundation Bylaws 页，补 raw_source。"""
import hashlib
import io
import sys

import duckdb

REF_DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
PATH = "04-现代研究文献/03-文献下载/07-网页参考/2026_openbsdfoundation_bylaws_webref.md"
URL = "https://www.openbsdfoundation.org/foundation/bylaws.html"
TITLE = "The OpenBSD Foundation Bylaws - 官方页（章程全文转录）"
BIB = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation Bylaws[EB/OL]. [2026-12-13]. "
       "https://www.openbsdfoundation.org/foundation/bylaws.html.")


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] 1")
        return 0
    data = io.open(PATH, "rb").read()
    con = duckdb.connect(REF_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute("SELECT MAX(CAST(id AS INTEGER)) FROM \"reference\"").fetchone()[0]
            dup = con.execute(
                'SELECT id FROM "reference" WHERE source_url=?', [URL]).fetchall()
            assert not dup, dup
            m += 1
            con.execute(
                "INSERT INTO \"reference\" (id,file_path,filename,format,title,author,year,"
                "language,file_size,sha256,bibliography_entry,source_url,download_date,"
                "status,created_at,updated_at,source_tier) VALUES "
                "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [str(m), PATH, PATH.split("/")[-1], "md", TITLE, "The OpenBSD Foundation",
                 2026, "en", len(data), hashlib.sha256(data).hexdigest(), BIB, URL, NOW,
                 "kaoju_new", NOW, NOW, "primary"])
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    sid = f"SRC-ref:{m}"
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute(
                "INSERT INTO raw_source (source_id,namespace,source_db,source_table,"
                "local_pk,title,source_type,carrier,source_layer,tier_basis,source_date,"
                "date_precision,first_hand,contemporary,retrospective,provenance_url,"
                "acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,"
                "local_path,date_certainty) VALUES "
                "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                 "references", str(m), TITLE, "official_doc", "web", 3,
                 "source_tier=primary（基金会官方页，章程全文转录）", "2026", "year",
                 True, True, False, URL, NOW, "web_supplement", "A",
                 "基金会官方页实抓；章程为加拿大 NFP 法范本的机构自定本", False, False,
                 None, NOW, NOW, "catalog_only", PATH, "unknown"],
            )
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    print(f"ref{m}\t{sid}\t{TITLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))