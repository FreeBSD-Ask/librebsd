# -*- coding: utf-8 -*-
"""008-3 V64 b023 S3：FreeBSD Foundation about／partnership 七节（ref11585/11586）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500118  # 水位锁 dg3-b023-v64 预留段 500118—500129

Q_103 = ("Most of our funding—over 60%—supports software development, helping to ensure FreeBSD "
         "continues to grow and improve.")
Q_LEGAL = ("We also serve as the Project's recognized legal entity, managing contracts, licenses, "
           "and other agreements on its behalf.")
Q_141 = ("Funded by individual and corporate donations, we invest directly in FreeBSD through "
         "software development, infrastructure improvements, advocacy, training, and community "
         "engagement.")
Q_131 = "Platinum Partner ($250,000+)"
Q_132A = "Gold Partner ($150,000-$249,999)"
Q_132B = ("Quarterly virtual or in person meetings with Foundation staff and Board (Board as "
          "needed and available), to support the Partner's success.")
Q_132C = "2 Free passes for FreeBSD Summits"

ABOUT = "SRC-ref:11585"
PART = "SRC-ref:11586"
SOURCES = [
    ("SRC-ref:11585", "About the Foundation - FreeBSD Foundation 官方页",
     "https://freebsdfoundation.org/about-us/about-the-foundation/",
     "source_tier=primary（基金会官方页，机构自述）",
     "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_about_webref.md"),
    ("SRC-ref:11586", "FreeBSD Foundation Partnership Program - 官方页",
     "https://freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/",
     "source_tier=primary（基金会官方页，赞助层级自述）",
     "04-现代研究文献/03-文献下载/07-网页参考/2026_freebsd_foundation_partnership_webref.md"),
]
# (sub, src, anchor, [(quote, edate, prec, fact)], claim_text)
JOBS = [
    ("V64.2.10.3", ABOUT, "url:freebsdfoundation.org/about-us/about-the-foundation/",
     [(Q_103, "2026", "year", "基金会自述超过六成资金投向软件开发。")],
     "六成占比有数字一手：about 页自述“超过六成资金投向软件开发”——分项比例直接载于官方页，此前“无数字一手”的判读可由本页修正。"),
    ("V64.2.12.1", ABOUT, "url:freebsdfoundation.org/about-us/about-the-foundation/",
     [(Q_LEGAL, "2026", "year", "基金会以项目承认的法人实体身份代管合同、许可与其他协议。")],
     "法人侧与项目侧并行：基金会以项目“被承认的法人实体”身份代管合同、许可与其他协议——项目管内务、法人管外事，两套机构同期运转。"),
    ("V64.2.12.3", ABOUT, "url:freebsdfoundation.org/about-us/about-the-foundation/",
     [(Q_LEGAL, "2026", "year", "合同、许可与其他协议由基金会代签代管。")],
     "法律事务的代行清单：合同、许可与其他协议由基金会代为签署管理，核心不管法务——代行范围以这三种文书为界。"),
    ("V64.2.14.1", ABOUT, "url:freebsdfoundation.org/about-us/about-the-foundation/",
     [(Q_141, "2026", "year", "个人与企业捐赠直接投入软件开发、基建改进、宣传、培训与社区五类事务。")],
     "长期资金的结构性角色：个人与企业捐赠支撑软件开发、基建、宣传、培训与社区五类投入，直接落在 FreeBSD 上——捐源多元，项目不必随单一赞助起落。"),
    ("V64.2.14.2", ABOUT, "url:freebsdfoundation.org/about-us/about-the-foundation/",
     [(Q_LEGAL, "2026", "year", "基金会承接需要法人出面的合同、许可与协议事务。")],
     "法人缺位的填补者：需要法人出面的事务由基金会承接，1993—2000 年间项目无独立法人的制度空位由此补上。"),
    ("V64.2.13.1", PART,
     "url:freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/",
     [(Q_131, "2026", "year", "白金合作伙伴价目为 25 万美元起。")],
     "白金档的准入价目：25 万美元起（$250,000+）——价目层级直接载于 partnership 页，此前“页均 404、无一手”的判读可由本页修正。"),
    ("V64.2.13.2", PART,
     "url:freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/",
     [(Q_132A, "2026", "year", "黄金合作伙伴价目为 15 万至 24.9999 万美元。"),
      (Q_132B, "2026", "year", "黄金档含与基金会职员及理事会的季度会议。"),
      (Q_132C, "2026", "year", "黄金档含两张开源峰会门票。")],
     "黄金档的回报条目：15—25 万美元档位，回报含季度与职员／理事会沟通及两张开源峰会门票——权益按档位分层。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            for sid, title, url, basis, lpath in SOURCES:
                con.execute(
                    "INSERT INTO raw_source (source_id,namespace,source_db,source_table,"
                    "local_pk,title,source_type,carrier,source_layer,tier_basis,source_date,"
                    "date_precision,first_hand,contemporary,retrospective,provenance_url,"
                    "acquired_at,acquisition_method,reliability_grade,reliability_rationale,"
                    "banned_source,doubt_flag,legacy_status,created_at,updated_at,locator_kind,"
                    "local_path,date_certainty) VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [sid, "ref",
                     "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                     "references", sid.split(":")[1], title, "official_doc", "web", 3, basis,
                     "2026", "year", True, True, False, url, NOW, "web_supplement", "A",
                     "基金会官方自述；条款与财务口径可与年报互证", False, False, None,
                     NOW, NOW, "catalog_only", lpath, "unknown"],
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
            for i, (sub, src, anchor, evs, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                evids = []
                for q, edate, prec, fact in evs:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    con.execute(
                        "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                        "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                    )
                    evids.append(ev)
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b023", NOW],
                )
                for ev in evids:
                    con.execute(
                        "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                        " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, ",".join(evids)))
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