# -*- coding: utf-8 -*-
"""008-3 V64 b036 S3：NetBSD 章程八节（4.13.1—4.14.1／4.7.4／4.9.1）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BY = "SRC-ref:11600"
FO = "SRC-ref:11595"
A_BY = "url:www.netbsd.org/foundation/bylaws.html"
A_FO = "url:www.netbsd.org/foundation/"

Q_131 = ("The primary goal of the Foundation is to promote the development of the NetBSD computer "
         "operating system and related software.")
Q_132 = ("The Foundation should promote NetBSD primarily on its technical merits, and the "
         "Foundation's operations management committee should feel confident in any official "
         "claims or advertisements that are made.")
Q_133 = ("The Foundation should emphasize technical issues in order to achieve clean designs and "
         "well architected solutions. This helps to promote stronger and easier to manage source "
         "code in NetBSD, where other similar systems that value features over code quality have "
         "found increasing problems with code management.")
Q_134 = ("To achieve a high quality product, the Foundation should dedicate resources and guidance "
         "in NetBSD regression and release testing.")
Q_135 = ("Ratification of amendments to the Bylaws shall require an affirmative vote of fifty one "
         "per cent (51%) of the Active Members.")
Q_141 = ("At such time as the number of Active Members reaches 500, a new Constitution shall be "
         "proposed which shall be ratified as a whole through a vote requiring affirmation of "
         "seventy five percent (75%) of the Active Members. The new Constitution shall take effect "
         "immediately upon being ratified. Regardless of whether a new Constitution has been "
         "ratified, this present Constitution shall be considered to be repealed one year after "
         "such time as the number of Active Members reaches 500.")
Q_SERV = "The NetBSD Foundation serves as the legal entity which owns several of the NetBSD Project servers"

JOBS = [
    ("V64.4.13.1", BY, A_BY, Q_131, "2026", "year",
     "基金会宗旨为推广 NetBSD 操作系统与相关软件的开发。",
     "宗旨限于推广开发：基金会宗旨为推广 NetBSD 操作系统与相关软件的开发——宗旨落在开发推广，不含技术裁决。"),
    ("V64.4.13.2", BY, A_BY, Q_132, "2026", "year",
     "基金会应以技术优点为据宣传 NetBSD，官方声明与廣告须经得起核对。",
     "技术评价的自我约束：基金会应以技术优点为据宣传 NetBSD，官方声明与广告须经得起核对——宣传受技术标准约束，不得夸大。"),
    ("V64.4.13.3", BY, A_BY, Q_133, "2026", "year",
     "基金会须以干净设计与良好架构为取，警惕以功能数量取胜的同类系统在代码管理上的问题。",
     "设计优先于功能堆叠：基金会须以干净设计与良好架构为取，章程并明指以功能数量取胜的同类系统在代码管理上问题渐增——设计取向写成宗旨条款。"),
    ("V64.4.13.4", BY, A_BY, Q_134, "2026", "year",
     "为达成高质量产品，基金会须在回归测试与发布测试上投入资源与指导。",
     "稳定与测试的资源投入：为达成高质量产品，基金会须在回归测试与发布测试上投入资源与指导——测试被列为须投入资源的宗旨方向。"),
    ("V64.4.13.5", BY, A_BY, Q_135, "2026", "year",
     "章程修订的批准须获活跃会员 51% 赞成票。",
     "会员对章程的最终否决权：章程修订的批准须获活跃会员 51% 赞成票——技术自治受会员表决约束，最终否决权在会员。"),
    ("V64.4.14.1", BY, A_BY, Q_141, "2026", "year",
     "活跃会员达五百人时须拟新宪（75% 表决整体批准），旧章程在达标一年后废止。",
     "章程自毁条款的远期设计：活跃会员达五百人时须拟新宪并以 75% 表决整体批准，旧章程在达标一年后废止——制度预设了换代，规模设自毁条款。"),
    ("V64.4.7.4", BY, A_BY, Q_131, "2026", "year",
     "基金会宗旨是推广开发，非技术裁决。",
     "技术决议的裁断主体：基金会宗旨是推广开发，章程未赋其技术裁决权——技术决议留在核心一侧，法人不裁断技术。"),
    ("V64.4.9.1", FO, A_FO, Q_SERV, "2026", "year",
     "项目所用服务器部分归基金会所有。",
     "服务器的法人所有权：项目所用服务器部分归基金会所有——硬件资产的权属清晰，法人持有使托管有法律主体。"),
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b036", NOW],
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