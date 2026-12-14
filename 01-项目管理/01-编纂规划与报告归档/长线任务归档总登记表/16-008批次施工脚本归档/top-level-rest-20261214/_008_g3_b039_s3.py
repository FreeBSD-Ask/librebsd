# -*- coding: utf-8 -*-
"""008-3 V64 b039 S3：hackathon 余节／列表存档／变更日志／发行序号十节（ch5）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
MAIL = "SRC-ref:10809"
HAK = "SRC-ref:10064"
PLUS = "SRC-ref:10810"
IDX = "SRC-ref:11172"
A_MAIL = "url:https://www.openbsd.org/mail.html"
A_HAK = "url:https://www.openbsd.org/hackathons.html"
A_PLUS = "url:https://www.openbsd.org/plus.html"
A_IDX = "url:https://www.openbsd.org/index.html"

Q_582 = ("In the months leading up to this, either Theo or Niels Provos had coined this new word "
         "hackathon.")
Q_583 = ("In our form, hackathons do not have talks, nor a specific schedule. People will arrive "
         "at a hackathon to work for a straight stretch of time on the projects they wish to, in "
         "the same room as the people who they need to talk to about their ideas. Hackathons are "
         "about writing code.")
Q_585 = ("The event space and accommodation is typically funded by donations to the OpenBSD "
         "Project, or by the OpenBSD Foundation, however most developers pay for their own travel.")
Q_5115 = ("The facilities are always chosen to be highly economical; generally near Universities "
          "or in cheaper locales.")
Q_594 = ("We want to help, but we wouldn't want to deprive you of a valuable learning experience, "
         "and no one wants to see the same question on the lists for the fifth time in a month.")
Q_5101 = ("misc@openbsd.org (Archive) User questions and answers, general questions. This is the "
          "most active list.")
Q_5102 = "This selection is intended to include all important and all user-visible changes."
Q_5105 = ("For a complete record of all changes, please see the \"source-changes\" mailing list, "
          "called \"OpenBSD CVS\" in the archives, or use CVS.")
Q_5123 = ("The current release is OpenBSD 8.0, released Oct 20, 2026. This is the 61st release.")
Q_5121 = "OpenBSD is developed entirely by volunteers."

JOBS = [
    ("V64.5.8.2", HAK, A_HAK, Q_582, "2026", "year",
     "hackathon 一词的拟造者有两说：筹备数月内或为 Theo，或为 Niels Provos。",
     "名称拟造者的两说：官方页自陈一词或由 Theo 或由 Niels Provos 拟造——拟造者只有两说并陈，无单一确证。"),
    ("V64.5.8.3", HAK, A_HAK, Q_583, "2026", "year",
     "黑客松不设演讲与日程，同室连时写代码，会议宗旨就是写代码。",
     "黑客松只写代码的会风：不设演讲与日程，同室连时写代码，会议宗旨就是写代码——形式被压到只留协作本体。"),
    ("V64.5.8.5", HAK, A_HAK, Q_585, "2026", "year",
     "场地与住宿通常由对项目或基金会的捐款出资，多数开发者自付差旅。",
     "会议经费的来源结构：场地住宿由项目或基金会捐款出资，多数开发者自付差旅——公费与自费按项分担。"),
    ("V64.5.11.5", HAK, A_HAK, Q_5115, "2026", "year",
     "场地向来择极为经济者，多在高校附近或物价较低的地方。",
     "压低开支的自述原话：场地向来择极为经济者，多在高校附近或物价较低处——省钱是明写的选址原则。"),
    ("V64.5.9.4", MAIL, A_MAIL, Q_594, "2026", "year",
     "官方礼法点明不愿在同一月内第五次看到同一问题，重复提问是共同体成本。",
     "重复提问的共同体成本：官方礼法点明不愿在同一月内第五次看到同一问题——重复提问被写成可感的共同体负担。"),
    ("V64.5.10.1", MAIL, A_MAIL, Q_5101, "2026", "year",
     "各主要列表均设归档入口（以最活跃的 misc 列表为例），讨论可回溯。",
     "列表存档的回溯能力：主要列表均设归档入口（以最活跃的 misc 为例），讨论可回溯——存档是列表面向的共同记忆。"),
    ("V64.5.10.2", PLUS, A_PLUS, Q_5102, "2026", "year",
     "官方变更日志页由人工选录，宣称涵盖一切重要且用户可见的改动。",
     "网页变更日志的公布：变更日志页由人工选录，宣称涵盖一切重要且用户可见的改动——公布面按重要性与可见性裁剪。"),
    ("V64.5.10.5", PLUS, A_PLUS, Q_5105, "2026", "year",
     "完整改动记录不在网页日志，而在 source-changes 列表存档或 CVS 历史。",
     "变更记录的保存载体：完整记录在 source-changes 列表存档或 CVS 历史，网页日志只是选录——载体分层，存档与仓库为底本。"),
    ("V64.5.12.3", IDX, A_IDX, Q_5123, "2026", "year",
     "2026 年 10 月 20 日发布的 OpenBSD 8.0 为第 61 个发行版，序号按累计发布数计。",
     "发行序号的累计算法：8.0 发布于 2026-10-20，官方页注明这是第 61 个发行版——序号是累计计数而非版本号推算。"),
    ("V64.5.12.1", IDX, A_IDX, Q_5121, "2026", "year",
     "官方首页自述项目完全由志愿者开发。",
     "志愿开发的沿革自述：官方首页自述项目完全由志愿者开发——志愿性写进首页的总述句。"),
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
            base = 500303
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500303 AND 500312"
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b039", NOW],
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