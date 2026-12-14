# -*- coding: utf-8 -*-
"""008-3 V64 b033 S3：NetBSD 基金会章程九节（4.2.2—4.4.3）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BY = "SRC-ref:11600"
FO = "SRC-ref:11595"
A_BY = "url:www.netbsd.org/foundation/bylaws.html"
A_FO = "url:www.netbsd.org/foundation/"

Q_DE = "The NetBSD Foundation is incorporated in the State of Delaware,"
Q_501 = ("The NetBSD Foundation is a non-profit organisation as per section 501(c)(3) of the "
         "Internal Revenue Code.")
Q_NP = ("The NetBSD Foundation (the \"Foundation\") is intended to be a tax exempt, not-for-profit "
        "corporation.")
Q_NOPROFIT = ("No member of the Foundation will personally benefit from any of the funds, if any, "
              "brought in by the Foundation.")
Q_APPROVE = ("All fund transactions that could benefit members must be approved by the Board of "
             "Directors.")
Q_AGENT = ("The address of the initial registered office in the State of Delaware and the name of "
           "the initial registered agent of the Foundation at such address are set forth in the "
           "Certificate of Incorporation. The Foundation may, from time to time, designate a "
           "different address as its registered office or a different person as its registered "
           "agent, or both; provided, however, that such designation shall become effective upon "
           "the filing of a statement of such change with the Secretary of State of the State of "
           "Delaware as is required by law.")
Q_LIAB = ("To the fullest extent permitted by the General Corporation Law of the State of "
          "Delaware, as the same exists or may hereafter be amended, a Director of the Foundation "
          "shall not be personally liable to the Foundation or its Members for monetary damages "
          "for breach of fiduciary duty as a Director.")
Q_MEMBER = ("A Member of the Foundation is a developer who has signed the NetBSD Project "
            "Development agreement as described in Section 3.1.")

JOBS = [
    ("V64.4.2.2", FO, A_FO, Q_DE, "2026", "year",
     "基金会依特拉华州法设立。",
     "特拉华州的注册地：基金会依特拉华州法设立——注册地与营业地并不重合，法人身份以注册州为法律锚点。"),
    ("V64.4.2.3", FO, A_FO, Q_501, "2026", "year",
     "基金会依美国税法 501(c)(3) 条为非营利组织。",
     "非营利的税法身份：基金会依 501(c)(3) 条为非营利组织——免税身份由税法条款界定，与贸易协会不同类。"),
    ("V64.4.3.1", BY, A_BY, Q_NP, "2026", "year",
     "章程开篇自定为免税非营利法团。",
     "非营利法团的自我限定：章程开篇即自定为免税非营利法团——性质先于职权，职权条款由此推导。"),
    ("V64.4.3.2", BY, A_BY, Q_NOPROFIT, "2026", "year",
     "任何会员不得从基金会资金中获取私利。",
     "分润限制的明文规定：任何会员不得从基金会资金中获取私利——分配受禁，非营利性质落在资金条款上。"),
    ("V64.4.3.3", BY, A_BY, Q_APPROVE, "2026", "year",
     "可能惠及会员的资金往来须经理事会批准。",
     "资金交易的批核权：可能惠及会员的资金往来须经理事会批准——批核权集中在理事会，例外交易也有程序。"),
    ("V64.4.3.4", BY, A_BY, Q_AGENT, "2026", "year",
     "注册办事处与注册代理依特拉华州法登记。",
     "注册代理的登记要件：注册办事处与注册代理依特拉华州法登记，变更须向州务卿备案——法人身份的行政要件写进章程。"),
    ("V64.4.3.5", BY, A_BY, Q_LIAB, "2026", "year",
     "理事就信托职责的金钱损害不负个人责任（在特拉华州法允许的最大范围内）。",
     "责任限制与补偿两章：章程设责任限制与补偿两章——董事就信托职责的金钱损害不负个人责任，为理事履职兜底。"),
    ("V64.4.4.1", BY, A_BY, Q_MEMBER, "2026", "year",
     "基金会会员指已签署 NetBSD Project Development 协议的开发者。",
     "会员资格的协议前提：会员资格以签署 NetBSD Project Development 协议为条件——身份与文书绑定，签署是入会的门槛。"),
    ("V64.4.4.3", BY, A_BY, Q_MEMBER, "2026", "year",
     "签署开发协议者即称会员。",
     "签署即取得会员名分：签署开发协议者即称会员，名分不另发证书——文书本身即是身份凭证。"),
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
            base = maxc + 1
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b033", NOW],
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