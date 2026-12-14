# -*- coding: utf-8 -*-
"""008-3 V64 b022 S3：FreeBSD CoC 四节＋新章程五节（ref3911/4370 复用，D1）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500108  # 他线 008-8 锁持 500098（活锁）；本批自 500108 起，事务内复核未撞号

Q_D1 = ("(This text is based on the LLVM Project's draft CoC, which in turn is based on the "
        "Django Project Code of Conduct, which is in turn based on wording from the Speak Up! "
        "project.)")
Q_D2 = "Publication date: 2020-06-09"
Q_D4 = ("If you believe someone is violating the code of conduct, we ask that you report it by "
        "emailing conduct@FreeBSD.org.")
Q_D5 = ("This code of conduct applies to all spaces managed by the FreeBSD project. This includes "
        "online chat, mailing lists, bug trackers, FreeBSD events such as the developer meetings "
        "and socials, and any other forums created by the project that the community uses for "
        "communication.")
Q_E1 = ("These revised bylaws will take effect in 2028, unless the Core Team elected in 2026 "
        "decides by two-thirds majority vote of the entire Core Team that they will take effect "
        "immediately, and announces this decision to the community.")
Q_E2 = ("The FreeBSD Core Team consists of up to seven Voting Members and two Alternate Members. "
        "Alternate Members participate in meetings and discussions but do not vote.")
Q_E3 = "Core Team Elections are held annually."
Q_E4 = ("An Active Contributor is someone who has an active src, ports, or doc commit bit and has "
        "committed to the main branch of the src, ports or doc repositories in the last twelve "
        "months, or who is an Incumbent Core Team Member.")
Q_E5 = ("The next core election will be held in April-May of 2028, unless the incoming Core Team "
        "decides to immediately enact the new bylaws, in which case the next election will be "
        "held in April-May of 2027.")

COC = "SRC-ref:3911"
BY = "SRC-ref:4370"
JOBS = [
    ("V64.1.12.1", COC, "ref3911#0", Q_D1, "2020-06-09", "day",
     "现行准则自述其派生链：LLVM 项目草案 CoC → Django 项目 CoC → Speak Up! 措辞。",
     "现行准则经三级派生：LLVM 草案 CoC、Django CoC 与 Speak Up! 措辞，现行文本处在这条派生链的末端。"),
    ("V64.1.12.2", COC, "ref3911#0", Q_D2, "2020-06-09", "day",
     "准则页单独标注公布日期为 2020-06-09。",
     "公布日期单独标注（2020-06-09），成为判定文本代际的参照点。"),
    ("V64.1.12.4", COC, "ref3911#0", Q_D4, "2020-06-09", "day",
     "违规报告统一投往 conduct@FreeBSD.org 邮箱。",
     "违规报告统一投往 conduct@FreeBSD.org 邮箱，不设分散入口。"),
    ("V64.1.12.5", COC, "ref3911#0", Q_D5, "2020-06-09", "day",
     "准则适用于项目管理的所有空间：在线聊天、邮件列表、缺陷跟踪、开发者会议与社交活动，以及项目创建的其他沟通场所。",
     "适用场所清单：在线聊天、邮件列表、缺陷跟踪、开发者会议与社交活动，以及项目创建的其他沟通场所。"),
    ("V64.1.13.1", BY, "ref4370#0", Q_E1, "2026", "year",
     "新章程默认 2028 年生效，除非 2026 年选出的核心以全体三分之二决定即刻生效并公告。",
     "新章程默认 2028 年生效；2026 年选出的核心得以全体三分之二决定即刻生效并向社区公告，过渡期由此保留例外通道。"),
    ("V64.1.13.2", BY, "ref4370#0", Q_E2, "2026", "year",
     "新章程规定核心至多七名表决成员与两名候补，候补参与议事但无表决权。",
     "新制把核心改为至多七名表决成员加两名无表决候补。"),
    ("V64.1.13.3", BY, "ref4370#0", Q_E3, "2026", "year",
     "新章程规定核心选举每年举行一次。",
     "新章程改年度选举，选举周期由两年缩为一年。"),
    ("V64.1.13.4", BY, "ref4370#0", Q_E4, "2026", "year",
     "活跃贡献者指持有 src、ports 或 doc 提交位且近十二个月在主分支有提交者，并含在任核心成员。",
     "资格以 src、ports、doc 三仓库近十二月有提交的活跃贡献者为准，并含在任核心成员。"),
    ("V64.1.13.5", BY, "ref4370#0", Q_E5, "2026", "year",
     "下次核心选举原定 2028 年 4—5 月；若新核心决意立即施行新章程，则提前至 2027 年 4—5 月。",
     "三分之二即刻生效条款改变选举日程：下次选举原定 2028 年，若新核心决意立即施行则提前至 2027 年。"),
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
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b022", NOW],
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