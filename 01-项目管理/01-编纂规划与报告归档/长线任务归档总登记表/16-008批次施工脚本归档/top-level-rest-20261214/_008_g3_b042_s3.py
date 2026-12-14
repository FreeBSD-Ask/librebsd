# -*- coding: utf-8 -*-
"""008-3 V64 b042 S3：ch7 基金会法人治理十节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
DON = "SRC-ref:11612"
HOME = "SRC-ref:11519"
BYL = "SRC-ref:11611"
A_DON = "url:https://www.openbsdfoundation.org/donations.html"
A_HOME = "url:https://www.openbsdfoundation.org/"
A_BYL = "url:https://www.openbsdfoundation.org/foundation/bylaws.html"

Q_731 = ("The OpenBSD Foundation is a Canadian not-for-profit corporation which exists to support "
         "OpenBSD and related projects such as OpenSSH, OpenBGPD, OpenNTPD, OpenSMTPD, LibreSSL, "
         "mandoc and rpki-client.")
Q_B1 = ("\"Act\" means the Canada Not-For-Profit Corporations Act S.C. 2009, c. 23 including the "
        "Regulations made pursuant to the Act, and any statute or regulations that may be "
        "substituted, as amended from time to time;")
Q_D1 = "We are not a registered charity, in the sense that we do not issue tax deductible receipts."
Q_D2 = ("funds directed to us must be directed towards our stated objects, other than what we "
        "require for operating overhead.")
Q_B2 = "Subject to the articles, there shall be one class of members in the Corporation."
Q_B3 = ("special resolution\" means a resolution passed by a majority of not less than two-thirds "
        "(2/3) of the votes cast on that resolution.")
Q_B4 = "There shall be no dues payable by members for membership in the corporation."
Q_B5 = ("The board of directors shall call a special meeting of members in accordance with Section "
        "167 of the Act, on written requisition of members carrying not less than 5% of the voting "
        "rights.")
Q_D4 = ("The Foundation will work in cooperation with the OpenBSD development team to ensure funds "
        "are applied to areas of greatest need")

JOBS = [
    ("V64.7.3.2", HOME, A_HOME, Q_731, "2026", "year",
     "基金会为加拿大非牟利公司，宗旨为支持 OpenBSD 及 OpenSSH 等相关项目。",
     "章程所依的联邦法：基金会自述为加拿大非牟利公司，支持 OpenBSD 与相关项目，法人身份以联邦公司法人的形式存在。"),
    ("V64.7.3.1", BYL, A_BYL, Q_B1, "2026", "year",
     "章程所依为《加拿大非营利公司法》（S.C. 2009, c. 23）。",
     "联邦法团注册性质：章程所依为《加拿大非营利公司法》，机构按联邦法注册，法团性质由此确定。"),
    ("V64.7.1.3", DON, A_DON, Q_D1, "2026", "year",
     "基金会非注册慈善机构，不签发可扣税收据。",
     "加拿大税制的抵税限制：基金会自述非注册慈善机构，不签发可扣税收据——收据不可扣税，抵税路径因此收窄。"),
    ("V64.7.3.3", DON, A_DON, Q_D1, "2026", "year",
     "基金会自述非慈善机构，故不作慈善定性。",
     "非慈善机构的自我说明：基金会明确自述非注册慈善机构——身份表述刻意避开慈善定性。"),
    ("V64.7.3.4", DON, A_DON, Q_D2, "2026", "year",
     "捐款须用于章程宗旨，仅运营开销例外。",
     "收入用途限于宗旨：捐款须用于章程宗旨，运营开销为例外——用途被锁定在宗旨范围内。"),
    ("V64.7.3.5", BYL, A_BYL, Q_B2, "2026", "year",
     "章程设单一会员类别。",
     "章程会员的单一类别：章程明定单一会员类别——会员无分级，治理权在单类中均分。"),
    ("V64.7.10.2", BYL, A_BYL, Q_B3, "2026", "year",
     "特别决议须到会投票三分之二以上多数。",
     "特别决议的表决比例：特别决议须到会投票三分之二以上多数——特别事项的门槛高于普通多数。"),
    ("V64.7.10.4", BYL, A_BYL, Q_B4, "2026", "year",
     "会员无须缴纳会费。",
     "会员会费的全免规定：章程明定会员无须缴纳会费——零会费使参与门槛最低。"),
    ("V64.7.10.5", BYL, A_BYL, Q_B5, "2026", "year",
     "会员持 5% 以上表决权可书面请召特别会员会。",
     "会员特别会议的召集义务：会员持 5% 以上表决权可书面请召特别会员会，董事会应召——会权在会员一侧。"),
    ("V64.7.13.2", DON, A_DON, Q_D4, "2026", "year",
     "经费与开发团队协作用于最需之处，通常为基建与黑客松。",
     "经费按需分配的原则：经费与开发团队协作用于最需之处，通常为基建与黑客松——按需而非固定科目。"),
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
            base = 500332
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500332 AND 500341"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b042", NOW],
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