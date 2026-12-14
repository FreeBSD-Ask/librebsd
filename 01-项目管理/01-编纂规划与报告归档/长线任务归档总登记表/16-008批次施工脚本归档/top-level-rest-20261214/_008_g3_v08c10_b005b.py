# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b005 续：V08.10.1.2—10.1.5 注册（四 claim＋五证据）。

来源 ref 10264（S1 四键命中，SRC-ref:10264 已存在）。D2 型块。
10.1.2 用两段连续引文（IMP 合同＋首台 IMP 装机），其余各一段。
"""
import sys
import duckdb

DB = r"04-现代研究文献/historical_claims.duckdb"
SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"
NOW = "2026-12-11"

Q_IMP1 = (
    "an RFQ was released by DARPA for the development of one of the key components, "
    "the packet switches called Interface Message Processors (IMP\u2019s). The RFQ was won "
    "in December 1968 by a group headed by Frank Heart at Bolt Beranek and Newman (BBN)."
)
Q_IMP2 = (
    "All this came together in September 1969 when BBN installed the first IMP at UCLA "
    "and the first host computer was connected."
)
Q_COORD = (
    "As the BBN team worked on the IMP\u2019s with Bob Kahn playing a major role in the "
    "overall ARPANET architectural design, the network topology and economics were "
    "designed and optimized by Roberts working with Howard Frank and his team at Network "
    "Analysis Corporation, and the network measurement system was prepared by "
    "Kleinrock\u2019s team at UCLA."
)
Q_MAIL = (
    "It was also in 1972 that the initial \u201chot\u201d application, electronic mail, was "
    "introduced. In March Ray Tomlinson at BBN wrote the basic email message send and "
    "read software, motivated by the need of the ARPANET developers for an easy "
    "coordination mechanism. In July, Roberts expanded its utility by writing the first "
    "email utility program to list, selectively read, file, forward, and respond to "
    "messages. From there email took off as the largest network application for over a "
    "decade."
)
Q_FOUR = (
    "Thus, by the end of 1969, four host computers were connected together into the "
    "initial ARPANET, and the budding Internet was off the ground. Even at this early "
    "stage, it should be noted that the networking research incorporated both work on the "
    "underlying network and work on how to utilize the network. This tradition continues "
    "to this day."
)

FACTS = {
    "10.1.2": [
        (Q_IMP1, "1968 年 12 月 DARPA 的 IMP 征询由 Frank Heart 领导的 BBN 团队赢得；IMP 是承担转发的分组交换机。"),
        (Q_IMP2, "1969 年 9 月 BBN 在 UCLA 安装首台 IMP，首台主机随即接通。"),
    ],
    "10.1.3": [
        (Q_COORD, "建设分工：BBN 团队研制 IMP（Bob Kahn 参与总体架构），Roberts 与 Howard Frank 的 Network Analysis Corporation 设计优化拓扑与经济性，Kleinrock 的 UCLA 团队承担网络测量系统。"),
    ],
    "10.1.4": [
        (Q_MAIL, "1972 年电子邮件成为首个热门应用：3 月 Ray Tomlinson 在 BBN 写出基本收发软件，7 月 Roberts 写出首个邮件工具，此后十年邮件为最大网络应用。"),
    ],
    "10.1.5": [
        (Q_FOUR, "到 1969 年底四台主机连成初始 ARPANET；早期研究同时覆盖底层网络与网络利用两个方向，此传统延续。"),
    ],
}
CLAIMS = {
    "10.1.2": ("网络接入分两段：主机经接口消息处理机（IMP）接入网络，IMP 作为分组交换机承担转发；IMP 研制合同于 1968 年 12 月授予 Frank Heart 领导的 BBN 团队，1969 年 9 月首台 IMP 在 UCLA 与首台主机接通。", "FACT"),
    "10.1.3": ("建设按分工推进：BBN 团队研制 IMP（Bob Kahn 参与总体架构），Roberts 与 Howard Frank 的 Network Analysis Corporation 设计并优化网络拓扑与经济性，Kleinrock 的 UCLA 团队承担网络测量系统。", "FACT"),
    "10.1.4": ("首批应用随网络投入而出现：1972 年电子邮件成为首个热门应用，3 月 Ray Tomlinson 在 BBN 写出基本收发软件（源于开发者协调需要），7 月 Roberts 扩展出首个邮件工具，此后十年邮件成为最大的网络应用。", "FACT"),
    "10.1.5": ("四节点网络成为后续建设的样板：到 1969 年底四台主机连成初始 ARPANET；早期研究即同时覆盖底层网络与网络利用两个方向，这一传统延续至今。", "FACT"),
}


def main(apply: bool) -> int:
    con = duckdb.connect(DB)
    try:
        if not apply:
            print("[dry-run]", {k: len(v) for k, v in FACTS.items()})
            return 0
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for sub in ("10.1.2", "10.1.3", "10.1.4", "10.1.5"):
                m += 1
                cid = f"CL-RM-{m}"
                evs = []
                for quote, fact in FACTS[sub]:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    con.execute(
                        "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                        " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, SRC, ANCHOR, quote, "en", fact, "quote",
                         "1969", "year", NOW],
                    )
                    evs.append(ev)
                text, ctype = CLAIMS[sub]
                con.execute(
                    "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level,"
                    " status, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, text, ctype, "L3", "supported", "supplement:V08-b005", NOW],
                )
                for ev in evs:
                    con.execute(
                        "INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at)"
                        " VALUES (?,?,?,?)",
                        [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, evs))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
        for sub, cid, evs in out:
            print(f"{sub}\t{cid}\t{','.join(evs)}")
        return 0
    finally:
        con.close()


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
