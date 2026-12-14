# -*- coding: utf-8 -*-
"""008-3 V64 b034 S3：NetBSD 基金会章程九节（4.4.4—4.8.1）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
BY = "SRC-ref:11600"
A_BY = "url:www.netbsd.org/foundation/bylaws.html"

Q_444 = ("Upon any withdrawal or termination of the membership of any Member, the membership, "
         "including all related voting rights, of such Member shall be terminated.")
Q_445 = ("This Constitution and any subordinate documents shall be made readily available to the "
         "public in the most widely accessible media possible.")
Q_453 = ("the Board of Directors may nominate Members as \"Members Emeritus\". Developers who have "
         "shown leadership and are highly respected within the community are generally good "
         "candidates for Emeritus status.")
Q_454 = ("All Members (including Emeritus Members) may withdraw from membership in the Foundation "
         "at any time upon written or electronic notice delivered to an Officer of the Foundation.")
Q_455 = ("After a withdrawal or termination of the membership of any Member, such former Member "
         "may reapply for membership in accordance with these Bylaws.")
Q_461 = ("Directors shall be chosen by a vote of the membership according to the procedures "
         "described in Article VII of these Bylaws.")
Q_462 = ("The Board of Directors asks for volunteers for the position of Vote Administrator from "
         "the Active Members and chooses one of the volunteers using a method that can be "
         "independently verified to be unbiased and fair.")
Q_463 = ("The Vote Administrator asks for volunteers for the position of Election Validator from "
         "the Active Members and chooses one of the volunteers randomly.")
Q_481 = ("The officers of the Foundation shall be appointed by the Board of Directors. The "
         "officers shall consist of a President, a Secretary and a Treasurer.")

JOBS = [
    ("V64.4.4.4", Q_444, "退会或除名即丧失会员资格连同全部表决权。",
     "退会与表决权的连带：退会或除名即丧失会员资格连同全部表决权。权利随身份终止，表决权不能脱离会员身份独立存续。"),
    ("V64.4.4.5", Q_445, "章程与附属文书须以最易得的媒介对公众开放。",
     "章程文本的对外可得：章程与附属文书须以最易得的媒介对公众开放。公开性写成制度义务，法人文本不设内部版本。"),
    ("V64.4.5.3", Q_453, "理事会可提名名誉会员，候选者为曾显示领导力、深受社群敬重者。",
     "名誉会员的提名授予：理事会可提名名誉会员，候选者为曾显示领导力、深受社群敬重者。授予权在理事会，标准是领导力与社群敬重。"),
    ("V64.4.5.4", Q_454, "会员可随时以书面或电子通知向职员退会。",
     "自愿退会的通知程序：会员可随时以书面或电子通知向职员退会。程序极简——一纸通知即可，无冷却期或审批。"),
    ("V64.4.5.5", Q_455, "退会或除名者可按章程重新申请会员。",
     "除名后的重新申请：退会或除名者可按章程重新申请会员。不作永久禁入——退出不是身份的终局。"),
    ("V64.4.6.1", Q_461, "理事依章程第七条程序由会员投票选出。",
     "理事会由开发者选出：理事依章程第七条程序由会员投票选出。法人权力源于技术共同体，理事的合法性来自会员选票。"),
    ("V64.4.6.2", Q_462, "选举管理人由理事会从活跃会员志愿者中以可独立验证的公平方法选出。",
     "选举管理人的设置：选举管理人由理事会从活跃会员志愿者中以可独立验证的公平方法选出——方法须公示名单与算法，随机源不可预知。"),
    ("V64.4.6.3", Q_463, "选举验证人由选举管理人从活跃会员志愿者中随机选出。",
     "验证人的随机遴选：选举验证人由选举管理人从活跃会员志愿者中随机抽出。遴选是随机的，验证过程可公开复查。"),
    ("V64.4.8.1", Q_481, "基金会职员由理事会任命，必设会长、秘书、司库三职。",
     "职员的法定配置：基金会职员由理事会任命，章程列会长、秘书、司库三职为必需，主席／副会长等为可选——“四职”应为三必需加可选，按章程原文校正。"),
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
            for i, (sub, q, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, BY, A_BY, q, "en", fact, "quote", "2026", "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b034", NOW],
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