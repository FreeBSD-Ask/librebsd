# -*- coding: utf-8 -*-
"""008-3 V64 b024 S3：基金会 partnership 三节＋financials 两节（ref11586/11589）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500129  # 水位锁 dg3-b024-v64 预留段 500129—500138

Q_133 = ("$10,000 Less Than 100 employees; $25,000 100 – 999; $50,000 1,000 – 4,999; "
         "$75,000 5,000 – 9,999; $100,000 10,000+")
Q_134 = ("Co-Marketing Opportunities: Your organization's brand prominently displayed on the "
         "Foundation website")
Q_135 = ("All Platinum level partners have access to a dedicated Foundation representative to act "
         "as liaison between the partner and the FreeBSD Project and community.")
Q_FIN = ("2026 Budget Summary 2026 Profit & Loss Report 2025 Budget Summary 2025 Profit & Loss "
         "Report 2024 Profit & Loss Report 2024 Balance Sheet 2024 Budget Summary")
Q_101 = "2025 Budget Summary 2025 Profit & Loss Report"

PART = "SRC-ref:11586"
FIN = "SRC-ref:11589"
JOBS = [
    ("V64.2.13.3", PART,
     "url:freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/", Q_133,
     "2026", "year",
     "白银档按企业人数五级定价：10 万—50 万美元区间按人数分档（100 人以下 1 万、100—999 人 2.5 万、1 000—4 999 人 5 万、5 000—9 999 人 7.5 万、10 000 人以上 10 万）。",
     "白银档的人数分级：价目按员工规模五档递进，100 人以下 1 万美元起、万人以上 10 万美元——小企业以低门槛入场，大企业按规模支付。"),
    ("V64.2.13.4", PART,
     "url:freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/", Q_134,
     "2026", "year",
     "合作营销权益首项为基金会官网的品牌展示位。",
     "赞助权益中的宣传位：合作营销项以基金会官网的品牌展示为首，社媒、期刊与博客的曝光再列其后——宣传资源按渠道分层。"),
    ("V64.2.13.5", PART,
     "url:freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/", Q_135,
     "2026", "year",
     "白金档伙伴配专职基金会代表，充任伙伴与项目／社区之间的联络人。",
     "企业联络人的设置：白金档配专职基金会代表作为伙伴与项目／社区之间的联络人——联络人只设于最高档位，其余档位仅保留季度沟通。"),
    ("V64.2.9.2", FIN,
     "url:freebsdfoundation.org/about-us/about-the-foundation/financials/", Q_FIN,
     "2026", "year",
     "基金会按年度公开预算摘要、损益表与资产负债表文件（2024—2026）。",
     "预算摘要的公开件：financials 页按年度并置预算摘要、损益表与资产负债表（2024—2026），摘要与完整文件同为公开件——年度报告的底账由此可核。"),
    ("V64.2.10.1", FIN,
     "url:freebsdfoundation.org/about-us/about-the-foundation/financials/", Q_101,
     "2026", "year",
     "2025 年度的预算摘要与损益表已公开。",
     "年度预算公开到摘要层级：2025 年度预算摘要与损益表并列公开，细目交由预算文件承载——页面本身只作入口，数字须在文件内核对。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute(
                "INSERT INTO raw_source (source_id,namespace,source_db,source_table,local_pk,"
                "title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,"
                "first_hand,contemporary,retrospective,provenance_url,acquired_at,"
                "acquisition_method,reliability_grade,reliability_rationale,banned_source,"
                "doubt_flag,legacy_status,created_at,updated_at,locator_kind,local_path,"
                "date_certainty) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                ["SRC-ref:11589", "ref",
                 "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                 "references", "11589", "Financials - FreeBSD Foundation 官方页", "official_doc",
                 "web", 3, "source_tier=primary（基金会官方页，财务公开索引）", "2026", "year",
                 True, True, False,
                 "https://freebsdfoundation.org/about-us/about-the-foundation/financials/",
                 NOW, "web_supplement", "A", "基金会官方财务索引；摘要与损益表可下载核对",
                 False, False, None, NOW, NOW, "catalog_only",
                 "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_financials_webref.md",
                 "unknown"],
            )
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            maxc = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            assert maxc < BASE_ID, f"号段被占: max={maxc} base={BASE_ID}"
            out = []
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b024", NOW],
                )
                con.execute(
                    "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                    " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                )
                out.append((sub, cid, ev))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for x in out:
        print("\t".join(x))
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))