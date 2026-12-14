# -*- coding: utf-8 -*-
"""008-3 V64 b045 S3：ch7 宗旨／捐赠渠道／董事十节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
HOME = "SRC-ref:11519"
BYL = "SRC-ref:11611"
DON = "SRC-ref:11612"
MEM = "SRC-ref:11616"
ACT = "SRC-ref:10063"
A_HOME = "url:https://www.openbsdfoundation.org/"
A_BYL = "url:https://www.openbsdfoundation.org/foundation/bylaws.html"
A_DON = "url:https://www.openbsdfoundation.org/donations.html"
A_MEM = "url:https://www.openbsdfoundation.org/membership.html"
A_ACT = "url:https://www.openbsdfoundation.org/activities.html"

Q_741 = ("Formally, the corporation's objects are to support and further the development, "
         "advancement, and maintenance of free software based on the OpenBSD operating system, "
         "including the operating system itself and related free software projects.")
Q_742 = ("related projects such as OpenSSH, OpenBGPD, OpenNTPD, OpenSMTPD, LibreSSL, mandoc and "
         "rpki-client.")
Q_761 = ("The OpenBSD foundation exists as a place where donations can be made to further "
         "OpenBSD, OpenSSH, and related software projects.")
Q_101 = ("The directors shall be elected to hold office for a term expiring not later than the "
         "close of the next annual meeting of members following the election.")
Q_103 = ("any proposal may include nominations for the election of directors if the proposal is "
         "signed by not less than 5% of members entitled to vote at the meeting at which the "
         "proposal is to be presented.")
Q_124 = ("Our Directors are currently: Ken Westerback, Toronto ON Nayden Markatchev, Calgary AB "
         "They can be contacted at directors@openbsdfoundation.org")
Q_791 = "Recurring Donations in CAD Monthly Donation 10 CAD : $10.00 CAD - monthly"
Q_792 = ("The OpenBSD Foundation has been registered with Benevity which is used by the corporate "
         "employee dontaion matching programs.")
Q_794 = "Receipts will be issued on request for donations of $500 or more by cheque."
Q_743 = ("The Foundation received $580,958 in new donations during its 2021 Fund raising Campaign. "
         "During 2021 the foundation paid out $267,000 to support its activities.")

JOBS = [
    ("V64.7.4.1", HOME, A_HOME, Q_741, "2026", "year",
     "法人宗旨正式表述：支持、增进与维护基于 OpenBSD 的自由软件及关联项目。",
     "宗旨条文的正式表述：法人宗旨为支持、增进与维护基于 OpenBSD 的自由软件及其关联项目。"),
    ("V64.7.4.2", HOME, A_HOME, Q_742, "2026", "year",
     "关联项目列名七项：OpenSSH、OpenBGPD、OpenNTPD、OpenSMTPD、LibreSSL、mandoc、rpki-client。",
     "七项关联项目的列名：OpenSSH、OpenBGPD、OpenNTPD、OpenSMTPD、LibreSSL、mandoc、rpki-client 七项列入法人关联范围。"),
    ("V64.7.6.1", DON, A_DON, Q_761, "2026", "year",
     "捐款用途指向 OpenBSD、OpenSSH 及相关软件项目。",
     "关联项目的资助名录：捐款用途指向 OpenBSD、OpenSSH 及相关软件项目。"),
    ("V64.7.10.1", BYL, A_BYL, Q_101, "2026", "year",
     "董事任期至下次年会末止。",
     "董事的选举与任期：董事当选任期至下次会员年会末止——任期按年更替。"),
    ("V64.7.10.3", BYL, A_BYL, Q_103, "2026", "year",
     "提案签满 5% 以上投票会员方可提名董事。",
     "会员提案的法定权：提案签满 5% 以上投票会员即可提名董事——会权含提名董事之权。"),
    ("V64.7.12.4", MEM, A_MEM, Q_124, "2026", "year",
     "董事名册公开列名二人（Westerback、Markatchev），并给联络信箱。",
     "董事名册的公开记载：名册公开列名二人（Westerback、Markatchev）并列联络信箱。"),
    ("V64.7.9.1", DON, A_DON, Q_791, "2026", "year",
     "提供 CAD／USD 定期小额月捐（10 起）。",
     "个人的定期小额捐：提供 CAD／USD 定期月捐，自 10 起——定期小额渠道面向个人开放。"),
    ("V64.7.9.2", DON, A_DON, Q_792, "2026", "year",
     "经 Benevity 接入企业员工配捐计划。",
     "企业配捐的申请渠道：基金会已注册 Benevity，用于企业员工配捐计划——企业配捐经第三方平台接入。"),
    ("V64.7.9.4", DON, A_DON, Q_794, "2026", "year",
     "500 美元以上支票捐赠应申请出具收据。",
     "支票捐赠的票据开具：500 美元以上支票捐赠应申请出具收据——收据有金额门槛。"),
    ("V64.7.14.3", ACT, A_ACT, Q_743, "2021", "year",
     "2021 年筹款新捐款 580 958 美元、支出 267 000 美元。",
     "捐赠总额的逐年披露：2021 年筹款新捐款 580 958 美元、支出 267 000 美元——年度总额与支出并置披露。"),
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
            base = 500374
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500374 AND 500383"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b045", NOW],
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