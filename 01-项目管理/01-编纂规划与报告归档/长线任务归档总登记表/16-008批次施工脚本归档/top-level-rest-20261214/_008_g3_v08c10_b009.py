# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b009：V08.10.4.1/10.4.5/10.6.1/10.6.4（ref10264 复用，D2）。"""
import sys
import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"

Q = {
 "41": ("This work was originally part of the packet radio program, but subsequently became a "
        "separate program in its own right. At the time, the program was called \u201cInternetting\u201d. "
        "Key to making the packet radio system work was a reliable end-end protocol that could "
        "maintain effective communication in the face of jamming and other radio interference, or "
        "withstand intermittent blackout such as caused by being in a tunnel or blocked by the local "
        "terrain. Kahn first contemplated developing a protocol local only to the packet radio "
        "network, since that would avoid having to deal with the multitude of different operating "
        "systems, and continuing to use NCP. However, NCP did not have the ability to address "
        "networks (and machines) further downstream than a destination IMP on the ARPANET and thus "
        "some change to NCP would also be required. (The assumption was that the ARPANET was not "
        "changeable in this regard). NCP relied on ARPANET to provide end-to-end reliability. If any "
        "packets were lost, the protocol (and presumably any applications it supported) would come to "
        "a grinding halt. In this model NCP had no end-end host error control, since the ARPANET was "
        "to be the only network in existence and it would be so reliable that no error control would "
        "be required on the part of the hosts. Thus, Kahn decided to develop a new version of the "
        "protocol which could meet the needs of an open-architecture network environment."),
 "45": ("Beginning with the first three networks (ARPANET, Packet Radio, and Packet Satellite) and "
        "their initial research communities, the experimental environment has grown to incorporate "
        "essentially every form of network and a very broad-based research and development community."),
 "61": ("the transition of the ARPANET host protocol from NCP to TCP/IP as of January 1, 1983. This "
        "was a \u201cflag-day\u201d style transition, requiring all hosts to convert simultaneously or be "
        "left having to communicate via rather ad-hoc mechanisms. This transition was carefully "
        "planned within the community over several years before it actually took place and went "
        "surprisingly smoothly"),
 "64": ("The transition of ARPANET from NCP to TCP/IP permitted it to be split into a MILNET "
        "supporting operational requirements and an ARPANET supporting research needs. Thus, by 1985, "
        "Internet was already well established as a technology supporting a broad community of "
        "researchers and developers,"),
}
FACTS = {
 "41": "无线分组研究原属分组无线计划、后独立为「Internetting」计划；关键是能在干扰与遮挡下维持通信的端到端协议，Kahn 因此决意另立新协议。",
 "45": "实验环境由 ARPANET、分组无线、分组卫星三网及其研究共同体起步，逐步纳入几乎一切网络形态。",
 "61": "ARPANET 主机协议于 1983 年 1 月 1 日由 NCP 切换为 TCP/IP，采「flag-day」同日强制切换，事先经社区数年规划、执行出人意料地平稳。",
 "64": "转换使 ARPANET 分立为军事用途的 MILNET 与研究用途的 ARPANET；至 1985 年 Internet 已支撑广泛研究与开发共同体。",
}
CLAIMS = {
 "10.4.1": ("无线分组研究有明确动因：原属分组无线计划、后独立成「Internetting」计划；关键是能在干扰与遮挡下维持通信的可靠端到端协议，Kahn 因 NCP 无法寻址 IMP 下游而决意另立新协议。", ["41"]),
 "10.4.5": ("实验网络留下可评估遗产：实验环境由 ARPANET、分组无线、分组卫星三网及其研究共同体起步，逐步纳入几乎一切网络形态。", ["45"]),
 "10.6.1": ("强制转换有完整的决策过程：ARPANET 主机协议于 1983 年 1 月 1 日由 NCP 切换为 TCP/IP，采「flag-day」同日强制切换，事先经社区数年规划、执行出人意料地平稳。", ["61"]),
 "10.6.4": ("研究环境随转换而重构：转换使 ARPANET 分立为军事用途的 MILNET 与研究用途的 ARPANET；至 1985 年 Internet 已支撑广泛研究与开发共同体。", ["64"]),
}


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] 4 claims, 4 evidence")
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
            for sub in ("10.4.1", "10.4.5", "10.6.1", "10.6.4"):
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
                         "1972-1985", "year", NOW],
                    )
                    evs.append(ev)
                con.execute(
                    "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level,"
                    " status, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, text, "FACT", "L3", "supported", "supplement:V08-b009", NOW],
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
