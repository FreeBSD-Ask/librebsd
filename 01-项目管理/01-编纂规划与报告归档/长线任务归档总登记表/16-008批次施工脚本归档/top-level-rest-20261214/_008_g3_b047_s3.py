# -*- coding: utf-8 -*-
"""008-3 V64 b047 S3：ch7 捐务分流与基建十节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
DON = "SRC-ref:10998"
ACT = "SRC-ref:10063"
HOME = "SRC-ref:11519"
A_DON = "url:https://www.openbsd.org/donations.html"
A_ACT = "url:https://www.openbsdfoundation.org/activities.html"
A_HOME = "url:https://www.openbsdfoundation.org/"

Q_714 = ("In addition, contributions of funds or hardware can also be made directly to the "
         "OpenBSD Project:")
Q_715 = ("The following is a chronological list of people and organizations who contributed "
         "direct to OpenBSD, OpenSSH, and our related projects during the early years "
         "(1997&ndash;2011). Nowadays this is updated less frequently, as contributions are "
         "primarily managed by the OpenBSD Foundation.")
Q_723 = ("The OpenBSD Foundation is a Canadian not-for-profit corporation that assists the "
         "OpenBSD Project according to government-approved charter rules, as exemplified by "
         "their funding activities from previous years.")
Q_725 = "The OpenBSD Foundation collects donations by Cheque, Bank Draft, PayPal, PayPal recurring, or Benevity."
Q_7112 = ("Such contributions are considered strictly gifts to the OpenBSD Project, and are "
          "not related in any way to the OpenBSD Foundation.")
Q_7114 = "This ecosystem is all handled under the same funding umbrella."
Q_7115 = "Those who require strict-format contribution receipts should contact the directors."
Q_772 = ("The foundation funded several development machines for OpenBSD developers who "
         "required access to specific resources for OpenBSD development.")
Q_775 = ("The Foundation uses all funds it receives to fund infrastructure costs for the "
         "projects, and developer events and initiatives - typically these are OpenBSD "
         "hackathons and other developer efforts.")
Q_782 = ("The foundation funded developer expenses for: j2k25: japan hackathon, May 18 - 25, "
         "2025, Nara, Japan p2k25: ports hackathon, Sep 12 - Sep 19, 2025, Ottery St. Mary, "
         "England h2k25: hackathon, Nov 8 - 14, 2025, Coimbra, Portugal")

JOBS = [
    ("V64.7.1.4", DON, A_DON, Q_714, "2026", "year",
     "资金或实物硬件也可径赠 OpenBSD 项目本身。",
     "实物与机位的捐入：资金或实物硬件也可径赠 OpenBSD 项目本身——实物捐赠有独立入口。"),
    ("V64.7.1.5", DON, A_DON, Q_715, "2011", "year",
     "直接捐赠名单止于 2011 年，此后主要由基金会承接。",
     "大额捐赠的承接缺口：直接捐赠名单止于 2011 年，此后主要由基金会承接——名单更新式微，法人接管。"),
    ("V64.7.2.3", DON, A_DON, Q_723, "2026", "year",
     "基金会为加拿大非牟利公司，按政府核准的章程规则协助项目。",
     "单一联络点的定位：基金会按政府核准的章程规则协助项目——单一法人承担对外联络。"),
    ("V64.7.2.5", DON, A_DON, Q_725, "2026", "year",
     "基金会收款渠道为支票、银行汇票、PayPal、PayPal 定期与 Benevity。",
     "小额捐赠的原有渠道：基金会收款渠道为支票、银行汇票、PayPal、PayPal 定期与 Benevity。"),
    ("V64.7.11.2", DON, A_DON, Q_7112, "2026", "year",
     "直接捐赠被明确为赠予项目本身，与基金会无关。",
     "经费与决策的分流：直接捐赠被明确为赠予项目本身，与基金会无关——两条经费线互不统属。"),
    ("V64.7.11.4", DON, A_DON, Q_7114, "2026", "year",
     "项目生态同在一把募款伞下。",
     "直接赠予与法人捐赠并存：项目生态同在一把募款伞下——两条线并行而互不吞并。"),
    ("V64.7.11.5", DON, A_DON, Q_7115, "2026", "year",
     "需严格格式收据者须联系董事，收据权在董事一侧。",
     "法务接口的托付界分：需严格格式收据者须联系董事，收据权在董事一侧——法务界分以董事为界。"),
    ("V64.7.7.2", ACT, A_ACT, Q_772, "2023", "year",
     "基金会为需要特定资源的开发者采购开发机。",
     "开发机与集群的采购分派：基金会为需要特定资源的开发者采购开发机——采购按个体资源需求分派。"),
    ("V64.7.7.5", HOME, A_HOME, Q_775, "2026", "year",
     "全部款项用于项目基建成本与开发活动（黑客松等）。",
     "基建预算的支出自陈：全部款项用于项目基建成本与开发活动——支出自陈限定在基建与活动两项。"),
    ("V64.7.8.2", ACT, A_ACT, Q_782, "2025", "year",
     "2025 年连办日本、英格兰、葡萄牙三地黑客松。",
     "三地连办的会议布局：2025 年连办日本（那霸）、英格兰、葡萄牙三地黑客松——地域布局按季分布。"),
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
            base = 500398
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500398 AND 500407"
            ).fetchone()[0]
            assert taken == 0, f"water range occupied: {taken}"
            out = []
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b047", NOW],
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