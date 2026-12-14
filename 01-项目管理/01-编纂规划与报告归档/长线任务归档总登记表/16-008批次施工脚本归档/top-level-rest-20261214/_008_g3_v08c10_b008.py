# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b008：V08.10.5.1/10.5.2/10.5.4/10.5.5（ref10264 复用，D2）。"""
import sys
import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"

Q = {
 "51a": ("Internet was based on the idea that there would be multiple independent networks of "
         "rather arbitrary design, beginning with the ARPANET as the pioneering packet switching "
         "network, but soon to include packet satellite networks, ground-based packet radio networks "
         "and other networks."),
 "51b": ("The idea of open-architecture networking was first introduced by Kahn shortly after "
         "having arrived at DARPA in 1972. This work was originally part of the packet radio "
         "program, but subsequently became a separate program in its own right. At the time, the "
         "program was called \u201cInternetting\u201d."),
 "52":  ("Some basic approaches emerged from this collaboration between Kahn and Cerf: Communication "
         "between two processes would logically consist of a very long stream of bytes (they called "
         "them octets). The position of any octet in the stream would be used to identify it. Flow "
         "control would be done by using sliding windows and acknowledgments (acks). The destination "
         "could select when to acknowledge and each ack returned would be cumulative for all packets "
         "received to that point."),
 "54":  ("The original Cerf/Kahn paper on the Internet described one protocol, called TCP, which "
         "provided all the transport and forwarding services in the Internet. Kahn had intended that "
         "the TCP protocol support a range of transport services, from the totally reliable sequenced "
         "delivery of data (virtual circuit model) to a datagram service in which the application made "
         "direct use of the underlying network service, which might imply occasional lost, corrupted "
         "or reordered packets. However, the initial effort to implement TCP resulted in a version "
         "that only allowed for virtual circuits. This model worked fine for file transfer and remote "
         "login applications, but some of the early work on advanced network applications, in "
         "particular packet voice in the 1970s, made clear that in some cases packet losses should "
         "not be corrected by TCP, but should be left to the application to deal with. This led to a "
         "reorganization of the original TCP into two protocols, the simple IP which provided only "
         "for addressing and forwarding of individual packets, and the separate TCP, which was "
         "concerned with service features such as flow control and recovery from lost packets. For "
         "those applications that did not want the services of TCP, an alternative called the User "
         "Datagram Protocol (UDP) was added in order to provide direct access to the basic service of "
         "IP."),
 "55":  ("DARPA let three contracts to Stanford (Cerf), BBN (Ray Tomlinson) and UCL (Peter Kirstein) "
         "to implement TCP/IP (it was simply called TCP in the Cerf/Kahn paper but contained both "
         "components). The Stanford team, led by Cerf, produced the detailed specification and within "
         "about a year there were three independent implementations of TCP that could interoperate."),
}
FACTS = {
 "51a": "Internet 构想源于多个独立异构网络互连：以 ARPANET 为先导，很快纳入分组卫星网与地面分组无线电网。",
 "51b": "开放架构联网思想由 Kahn 于 1972 年抵 DARPA 后提出，原属分组无线计划、后独立成「Internetting」计划。",
 "52":  "Kahn 与 Cerf 的合作形成若干基本思路：字节流以位置标识、滑动窗口与累计确认实现流控。",
 "54":  "Cerf/Kahn 论文所述单一 TCP 经实现检验后拆分为 IP（寻址与转发）与 TCP（流控与丢失恢复），并加 UDP。",
 "55":  "DARPA 向斯坦福（Cerf）、BBN（Tomlinson）、UCL（Kirstein）下达三张实现合同；斯坦福团队约一年做出可互操作的三种实现。",
}
CLAIMS = {
 "10.5.1": ("网际互连研究始于问题设定：以多个独立异构网络互连为起点，开放架构联网思想由 Kahn 于 1972 年提出，"
            "原属分组无线计划、后独立为「Internetting」计划。", ["51a", "51b"]),
 "10.5.2": ("两位发起人各有分工叙事：Kahn 与 Cerf 的合作形成若干基本思路——进程间通信视为长字节流、"
            "以位置标识字节、用滑动窗口与累计确认实现流控。", ["52"]),
 "10.5.4": ("论文发表促成共识形成：Cerf/Kahn 论文的单一 TCP 经实现检验后拆分为 IP 与 TCP，"
            "并为无需 TCP 的应用加 UDP。", ["54"]),
 "10.5.5": ("研究计划获得资助延续：DARPA 向斯坦福、BBN、UCL 下达三张实现合同，斯坦福团队约一年做出"
            "可互操作的三种 TCP 实现。", ["55"]),
}


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] 4 claims, 5 evidence")
        return 0
    con = duckdb.connect(CLM_DB)
    try:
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
            for sub in ("10.5.1", "10.5.2", "10.5.4", "10.5.5"):
                text, qkeys = CLAIMS[sub]
                m += 1
                cid = f"CL-RM-{m}"
                evs = []
                for qk in qkeys:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    con.execute(
                        "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                        " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, SRC, ANCHOR, Q[qk], "en", FACTS[qk], "quote",
                         "1972-1974", "year", NOW],
                    )
                    evs.append(ev)
                con.execute(
                    "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level,"
                    " status, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, text, "FACT", "L3", "supported", "supplement:V08-b008", NOW],
                )
                for ev in evs:
                    con.execute(
                        "INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at)"
                        " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, evs))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for sub, cid, evs in out:
        print(f"{sub}\t{cid}\t{','.join(evs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
