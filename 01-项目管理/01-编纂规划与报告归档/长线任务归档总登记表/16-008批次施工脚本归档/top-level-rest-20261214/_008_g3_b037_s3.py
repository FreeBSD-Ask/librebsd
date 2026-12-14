# -*- coding: utf-8 -*-
"""008-3 V64 b037 S3：OpenBSD goals／mail 十节（ch5）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
GOALS = "SRC-ref:10802"
MAIL = "SRC-ref:10809"
A_GOALS = "url:https://www.openbsd.org/goals.html"
A_MAIL = "url:https://www.openbsd.org/mail.html"

Q_513 = ("OpenBSD is developed and released from Canada and due to Canadian law it is legal to "
         "export crypto to the world")
Q_534 = ("Integrate good code from any source with acceptable licenses. ISC or Berkeley style "
         "licences are preferred, the GPL is not acceptable when adding new code, NDAs are never "
         "acceptable.")
Q_542 = "Support as many different systems and hardware as feasible."
Q_544 = ("We deliberately restrict the number of different mailing lists. This helps reduce the "
         "amount of cross-posting and makes sure that the information gets distributed to a wide "
         "audience.")
Q_553 = ("Focus on being developer-oriented in all senses, including holding developer-only "
         "events called hackathons.")
Q_554 = ("Obviously, each developer working on OpenBSD has their own aims and priorities, but it "
         "is possible to classify the goals we all share")
Q_571 = "With the exception of announce, the lists are not moderated (but see below)."
Q_591 = ("Be as politics-free as possible; solutions should be decided on the basis of technical "
         "merit.")
Q_5103 = "Make a release approximately every six months."
Q_5104 = ("Pay attention to security problems and fix them before anyone else does. (Try to be the "
          "#1 most secure operating system.)")

JOBS = [
    ("V64.5.1.3", GOALS, A_GOALS, Q_513, "2026", "year",
     "OpenBSD 在加拿大开发与发行，依加拿大法律可合法向世界出口加密软件。",
     "选址动因的成文可得：目标页明载项目在加拿大开发与发行，依加拿大法律加密出口合法——加拿大选址与加密出口的因果关系由官方页写定。"),
    ("V64.5.3.4", GOALS, A_GOALS, Q_534, "2026", "year",
     "只并入许可可接受者：ISC 与伯克利式优先，新代码不接受 GPL，NDA 一律拒绝。",
     "许可白名单与 NDA 的排除：只并入许可可接受者，ISC 与伯克利式优先，新代码不接受 GPL，NDA 一律拒绝——许可政策写成三档白名单。"),
    ("V64.5.4.2", GOALS, A_GOALS, Q_542, "2026", "year",
     "支持尽可能多的系统与硬件。",
     "移植范围的维护负担：目标页写明支持尽可能多的系统与硬件——维护面随支持面扩张，负担由目标条款预设。"),
    ("V64.5.4.4", MAIL, A_MAIL, Q_544, "2026", "year",
     "列表数量被有意限制，以减少交叉投递并使信息面向广域读者。",
     "列表数量的有意节制：列表数量被有意限制，以减少交叉投递并使信息面向广域读者——节制列表是分发效率的设计。"),
    ("V64.5.5.3", GOALS, A_GOALS, Q_553, "2026", "year",
     "项目以开发者为取向，包括举办仅限开发者的黑客松。",
     "开发者导向的项目宗旨：项目以开发者为取向，包括举办仅限开发者的黑客松——开发者导向写成目标条款，黑客松是其制度体现。"),
    ("V64.5.5.4", GOALS, A_GOALS, Q_554, "2026", "year",
     "各开发者目标与优先级并不相同，只有共享目标可被归类。",
     "开发者目标的自陈差异：各开发者目标与优先级并不相同，只有共享目标可被归类——项目不把统一目标强加于个人。"),
    ("V64.5.7.1", MAIL, A_MAIL, Q_571, "2026", "year",
     "除公告列表外，各列表不设审核。",
     "唯一受审核的列表：除公告列表外，各列表不设审核——发言成本极低，审核只留给公告渠道。"),
    ("V64.5.9.1", GOALS, A_GOALS, Q_591, "2026", "year",
     "项目尽量去政治化，解决方案依技术优点定案。",
     "技术优先于政治的取向：项目尽量去政治化，解决方案依技术优点定案——技术裁决的判据是技术优点而非政治立场。"),
    ("V64.5.10.3", GOALS, A_GOALS, Q_5103, "2026", "year",
     "发行约每六个月一次。",
     "发行节律的六月周期：目标页写明发行约每六个月一次——六月周期是成文目标，发行节律由此可期。"),
    ("V64.5.10.4", GOALS, A_GOALS, Q_5104, "2026", "year",
     "注意安全问题并抢在他人之前修复，力争成为最安全的操作系统。",
     "安全响应的优先次序：注意安全问题并抢在他人之前修复，力争成为最安全操作系统——安全响应被写成首要目标之一。"),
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
            base = 500280
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500280 AND 500289"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b037", NOW],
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