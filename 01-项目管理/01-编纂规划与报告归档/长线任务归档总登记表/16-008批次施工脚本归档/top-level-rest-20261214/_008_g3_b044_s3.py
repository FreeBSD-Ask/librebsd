# -*- coding: utf-8 -*-
"""008-3 V64 b044 S3：ch8 DragonFly 团队／募捐十节。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
TEAM = "SRC-ref:10414"
DON = "SRC-ref:10553"
A_TEAM = "url:https://www.dragonflybsd.org/team/"
A_DON = "url:https://www.dragonflybsd.org/donations/"

Q_821 = ("The DragonFly Project, like many open source projects, is a technical project supported by "
         "a team of geographically separated people.")
Q_822 = ("There are no restrictions on who can contribute or how you can contribute, other than "
         "peer standards.")
Q_823 = "Here's the list but it may be incomplete."
Q_824 = ("Matt is the founder of The DragonFly Project. Matt is also the principal code contributor "
         "to DragonFly BSD and supports the website and other online resources for this project.")
Q_1044 = ("Matthew Dillon manages the account separately, and all money goes to DragonFly hardware "
          "or code bounties.")
Q_8121 = ("DragonFly is not yet incorporated as a non-profit, meaning no tax benefit is available "
          "for donating time or goods to the project.")
Q_8122 = ("However, developers can still use your contributed hardware and you can make "
          "non-tax-deductible donations through PayPal.")
Q_8132 = "We list donors here but we don't link back; this is not for advertising."
Q_8133 = ("We have a separate page for code bounties. Welcome to sponsor the projects there and/or "
          "create new code bounties.")
Q_8134 = ("You and the donating/receiving party must independently resolve any delivery issues. The "
          "DragonFly BSD Project is not responsible for any transactions.")

JOBS = [
    ("V64.8.2.1", TEAM, A_TEAM, Q_821, "2026", "year",
     "项目自述为地理上分散的人群组成的技术项目团队。",
     "地理上分散的团队：项目自述为地理分散人群组成的技术项目——组织形态先于制度文本存在。"),
    ("V64.8.2.2", TEAM, A_TEAM, Q_822, "2026", "year",
     "贡献无准入门槛，除同侪标准外不限方式。",
     "无准入限制的公开说法：贡献无门槛，除同侪标准外不限方式——准入程序以同侪标准替代。"),
    ("V64.8.2.3", TEAM, A_TEAM, Q_823, "2026", "year",
     "官方名册自陈可能不完整。",
     "名单的不完整声明：官方名册自陈可能不完整——名册是列举而非全录。"),
    ("V64.8.2.4", TEAM, A_TEAM, Q_824, "2026", "year",
     "Dillon 为项目创始者、首席代码贡献者，并自维网站与在线资源。",
     "创始人的多重角色：创始者、首席代码贡献者、网站与在线资源维护者三职集于一身。"),
    ("V64.8.10.4", DON, A_DON, Q_1044, "2026", "year",
     "捐款账户由 Dillon 个人分开管理，款项全用于硬件或代码悬赏。",
     "资金账户的个人持有：捐款账户由 Dillon 个人分开管理——账户名义在个人，不在法人。"),
    ("V64.8.12.1", DON, A_DON, Q_8121, "2026", "year",
     "项目尚未注册非营利法人，捐赠时间或实物均无税收优惠。",
     "未设非营利的自述：项目尚未注册非营利法人，捐赠无税收优惠——法人缺位由官方页明写。"),
    ("V64.8.12.2", DON, A_DON, Q_8122, "2026", "year",
     "无税收优惠下，开发者仍可使用捐入硬件，捐款经 PayPal 作非可扣除捐赠。",
     "无税收优惠的后果：捐赠不可扣税，只能走非可扣除通道——捐赠激励因此受限。"),
    ("V64.8.13.2", DON, A_DON, Q_8132, "2026", "year",
     "捐赠者按年列名公示，不设回链，明言非广告。",
     "捐赠名单的逐年公示：捐赠者按年列名、不设回链、明言非广告——公示是致谢而非营销。"),
    ("V64.8.13.3", DON, A_DON, Q_8133, "2026", "year",
     "悬赏页单列，欢迎赞助既有悬赏或另立新悬赏。",
     "赞助形式的开放余地：悬赏页单列，欢迎赞助既有悬赏或另立新项——赞助形式对第三方开放。"),
    ("V64.8.13.4", DON, A_DON, Q_8134, "2026", "year",
     "硬件捐赠的交付争议由捐赠方与受赠方自行解决，项目不承担交易责任。",
     "硬件捐赠的交易免责：交付争议由双方自理、项目免责——法人缺位下以免责条款划清责任。"),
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
            base = 500357
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500357 AND 500366"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b044", NOW],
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