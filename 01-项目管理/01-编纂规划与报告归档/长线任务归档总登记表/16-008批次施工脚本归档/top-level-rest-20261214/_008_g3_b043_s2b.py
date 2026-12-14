# -*- coding: utf-8 -*-
"""008-3 V64 b043 S2b：ref10063 原位修正（academic_work 占位 → official_doc／层 3／A）。"""
import hashlib
import io
import sys

import duckdb

REF_DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
RID = "10063"
PATH = "04-现代研究文献/03-文献下载/07-网页参考/2026_openbsdfoundation_activities_webref.md"
URL = "https://www.openbsdfoundation.org/activities.html"
TITLE = "The OpenBSD Foundation - Foundation Activities（官方年度资助清单页）"
BIB = ("THE OPENBSD FOUNDATION. Foundation Activities[EB/OL]. [2026-12-13]. "
       "https://www.openbsdfoundation.org/activities.html.")


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] ref10063 fix")
        return 0
    data = io.open(PATH, "rb").read()
    con = duckdb.connect(REF_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            old = con.execute(
                'SELECT title,format,source_url,status FROM "reference" WHERE id=?', [RID]).fetchone()
            assert old[2] == URL, old
            con.execute(
                'UPDATE "reference" SET file_path=?,filename=?,format=?,title=?,author=?,year=?,'
                'language=?,file_size=?,sha256=?,bibliography_entry=?,download_date=?,'
                'status=?,updated_at=?,source_tier=? WHERE id=?',
                [PATH, PATH.split("/")[-1], "md", TITLE, "The OpenBSD Foundation", 2026, "en",
                 len(data), hashlib.sha256(data).hexdigest(), BIB, NOW, "verified", NOW,
                 "primary", RID],
            )
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute(
                "UPDATE raw_source SET title=?,source_type=?,source_layer=?,tier_basis=?,"
                "source_date=?,date_precision=?,first_hand=?,contemporary=?,retrospective=?,"
                "provenance_url=?,acquired_at=?,acquisition_method=?,reliability_grade=?,"
                "reliability_rationale=?,legacy_status=?,updated_at=?,locator_kind=?,local_path=?"
                " WHERE source_id=?",
                [TITLE, "official_doc", 3, "source_tier=primary（基金会官方页，年度资助清单）",
                 "2026", "year", True, True, False, URL, NOW, "web_supplement", "A",
                 "基金会官方页实抓；逐年资助科目与金额为自陈", "web_supplement", NOW,
                 "catalog_only", PATH, f"SRC-ref:{RID}"],
            )
            assert con.execute(
                "SELECT COUNT(*) FROM raw_source WHERE source_id=? AND source_type='official_doc' "
                "AND source_layer=3 AND reliability_grade='A'", [f"SRC-ref:{RID}"]).fetchone()[0] == 1
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    print(f"ref{RID} upgraded to official_doc/layer3/A")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))