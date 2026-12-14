# -*- coding: utf-8 -*-
"""008-3 V64 b041 S3：ch6 九节（个人领导与项目制度化）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
MAIL = "SRC-ref:10809"
HAK = "SRC-ref:10064"
GOALS = "SRC-ref:10802"
IDX = "SRC-ref:11172"
POL = "SRC-ref:10672"
PLUS = "SRC-ref:10810"
BYL = "SRC-ref:11611"
A_HAK = "url:https://www.openbsd.org/hackathons.html"
A_MAIL = "url:https://www.openbsd.org/mail.html"
A_GOALS = "url:https://www.openbsd.org/goals.html"
A_IDX = "url:https://www.openbsd.org/index.html"
A_POL = "url:https://www.openbsd.org/policy.html"
A_PLUS = "url:https://www.openbsd.org/plus.html"
A_BYL = "url:https://www.openbsdfoundation.org/foundation/bylaws.html"

Q_631 = ("please contact Theo de Raadt (who generally has the most knowledge about upcoming "
         "options)")
Q_642 = ("Be as politics-free as possible; solutions should be decided on the basis of technical "
         "merit.")
Q_643 = ("Our efforts emphasize portability, standardization, correctness, proactive security and "
         "integrated cryptography. As an example of the effect OpenBSD has, the popular OpenSSH "
         "software comes from OpenBSD.")
Q_644 = ("Pay attention to security problems and fix them before anyone else does. (Try to be the "
         "#1 most secure operating system.)")
Q_654 = ("Copyright law is complex, OpenBSD policy is simple &mdash; OpenBSD strives to provide code "
         "that can be freely used, copied, modified, and distributed by anyone and for any purpose.")
Q_663 = ("People will arrive at a hackathon to work for a straight stretch of time on the projects "
         "they wish to, in the same room as the people who they need to talk to about their ideas.")
Q_683 = ("This selection is intended to include all important and all user-visible changes.")
Q_6122 = ("Our official bylaws are a txt document, bylaws.txt They are reproduced below:")
Q_6124 = ("The OpenBSD Foundation is a Canadian not-for-profit corporation which exists to support "
          "OpenBSD and related projects such as OpenSSH, OpenBGPD, OpenNTPD, OpenSMTPD, LibreSSL, "
          "mandoc and rpki-client.")

JOBS = [
    ("V64.6.3.1", HAK, A_HAK, Q_631, "2026", "year",
     "活动资助与差旅事项由官方页把联络人写为 Theo de Raadt。",
     "创始人身份的联络方式：官方页把资助与差旅事项的联络人写为 Theo 本人，个人即对外接口。"),
    ("V64.6.4.2", GOALS, A_GOALS, Q_642, "2026", "year",
     "路线声明要求尽量去政治化，解决方案依技术优点定案。",
     "去政治化的路线声明：路线声明要求尽量去政治化，解决方案依技术优点定案——这是项目层面的路线而非个人好恶。"),
    ("V64.6.4.3", IDX, A_IDX, Q_643, "2026", "year",
     "首页自述把集成加密列为着力方向，并称 OpenSSH 出自 OpenBSD。",
     "加密整合的路线选择：首页自述把集成加密列为着力方向，并称 OpenSSH 出自 OpenBSD——路线选择被写成自我陈述。"),
    ("V64.6.4.4", GOALS, A_GOALS, Q_644, "2026", "year",
     "安全优先被写成首要目标：抢在他人之前修复问题，力争最安全操作系统。",
     "安全优先的路线提法：安全优先被写成首要目标，抢在他人之前修复问题——路线提法与 5.10.4 同一目标的另一面。"),
    ("V64.6.5.4", POL, A_POL, Q_654, "2026", "year",
     "许可政策自述简易：版权法复杂，OpenBSD 政策简单，代码可被任何人为任何目的使用复制修改分发。",
     "许可政策的简易性：许可政策自述简易，代码可被任何人为任何目的使用、复制、修改、分发——简易性是对外自我定位。"),
    ("V64.6.6.3", HAK, A_HAK, Q_663, "2026", "year",
     "黑客松是分工协调的会聚场所：同在室内，与需要洽谈想法的人同室工作。",
     "分工协调的会聚场所：黑客松把需要洽谈想法的人同室聚集——会聚场所与日常邮件异步协作互为补充。"),
    ("V64.6.8.3", PLUS, A_PLUS, Q_683, "2026", "year",
     "当前改动即时登载于 -current 变更日志，宣称涵盖重要且用户可见者。",
     "改动即时上网的佐证：当前改动即时登载于变更日志，宣称涵盖重要且用户可见者——改动以日志形式即时可查。"),
    ("V64.6.12.2", BYL, A_BYL, Q_6122, "2026", "year",
     "基金会自有章程为成文 txt 本（bylaws.txt），官方页转录全文并引加拿大 NFP 法。",
     "基金会自有章程的成文：基金会自有章程为成文 txt 本，官方页转录全文并引加拿大 Not-For-Profit Corporations Act——制度成文有正式文本。"),
    ("V64.6.12.4", "SRC-ref:11519", "url:https://www.openbsdfoundation.org/", Q_6124, "2026", "year",
     "基金会身份表述为加拿大非牟利公司，支持 OpenBSD 及 OpenSSH 等相关项目。",
     "非慈善机构的身份表述：基金会身份表述为加拿大非牟利公司，支持 OpenBSD 及相关项目——不是慈善机构，身份以法人公司形式表述。"),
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
            base = 500319
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500319 AND 500327"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b041", NOW],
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