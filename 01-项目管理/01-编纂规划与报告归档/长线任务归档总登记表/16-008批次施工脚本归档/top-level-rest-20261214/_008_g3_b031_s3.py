# -*- coding: utf-8 -*-
"""008-3 V64 b031 S3：Foundation about／章程四节（2.12.5／2.8.1／2.9.1／2.7.1）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BASE_ID = 500203  # 他线已占至 500202，本批自 500203 起

ABOUT = "SRC-ref:11585"
BY = "SRC-ref:4370"
A_ABOUT = "url:freebsdfoundation.org/about-us/about-the-foundation/"
A_BY = "ref4370#0"

Q_BYDATE = "These bylaws were approved by a vote of active committers on August 28, 2000."
Q_DONOR = ("Funded by individual and corporate donations, we invest directly in FreeBSD through "
           "software development, infrastructure improvements, advocacy, training, and community "
           "engagement.")
Q_VALUES = ("Innovation: Always on the cutting edges of OS design and implementation. "
            "Transparency: We run an open non-profit from finances to development process. "
            "Professionalism: Embody and cultivate the skills and good judgment necessary to "
            "advance the FreeBSD community. Quality: Support and produce, to the highest "
            "standards, software and associated collateral. Trustworthy: Act as responsible "
            "stewards of the project's reputation, IP, and financial health.")
Q_WHAT = ("Community & Events: Facilitating collaboration through conferences, summits, and "
          "travel grants, while promoting FreeBSD at industry events worldwide. Software "
          "Development: Funding and managing new features, urgent fixes, and long-term "
          "improvements to keep FreeBSD stable, secure, and innovative. Security: Strengthening "
          "the capacity and responsiveness of the Security Team to ensure timely fixes and peace "
          "of mind. Quality Assurance: Expanding automated testing, continuous integration, and "
          "test coverage to deliver a reliable and secure operating system. New User Experience: "
          "Improving onboarding processes and documentation while supporting newcomers as they "
          "join and grow within the community. Training & Education: Providing workshops, "
          "educational resources, and training programs to expand FreeBSD skills and grow the "
          "contributor base.")

JOBS = [
    ("V64.2.12.5", BY, A_BY, Q_BYDATE, "2000-08-28", "day",
     "章程经活跃提交者表决于 2000 年 8 月 28 日通过。",
     "章程批准日的参照作用：章程经活跃提交者表决于 2000 年 8 月 28 日通过，与法人设立年（2000）同期——两制并轨的时间参照由此确立。"),
    ("V64.2.8.1", ABOUT, A_ABOUT, Q_DONOR, "2026", "year",
     "基金会的资金来自个人与企业捐赠。",
     "个人与企业并行的捐源：资金来自个人与企业捐赠，无单一主导出资方——捐源结构并列，项目不必依附单一赞助者。"),
    ("V64.2.9.1", ABOUT, A_ABOUT, Q_VALUES, "2026", "year",
     "about 页列核心价值五条：创新、透明、专业、质量与可信。",
     "核心价值逐字可得：about 页列创新、透明、专业、质量与可信五条，透明原则的成文措辞为 open non-profit——此前“无 core values 逐字表”的判读可由本页修正。"),
    ("V64.2.7.1", ABOUT, A_ABOUT, Q_WHAT, "2026", "year",
     "基金会的项目分作社区与活动、软件开发、安全、质量保证、新人体验、培训与教育六类。",
     "资助活动的分类以官方页为准：社区与活动、软件开发、安全、质量保证、新人体验、培训与教育六类并置——“开发、宣传、基建三分”的口径过窄，官方页实列六类。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b031", NOW],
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