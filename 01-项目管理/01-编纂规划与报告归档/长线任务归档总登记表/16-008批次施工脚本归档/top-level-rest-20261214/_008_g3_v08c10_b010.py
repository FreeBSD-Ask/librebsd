# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b010：V08.10.4.3/10.4.4/10.6.3（ref10264 复用，D2）。"""
import sys
import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"

Q = {
 "43": ("Black boxes would be used to connect the networks; these would later be called gateways "
        "and routers. There would be no information retained by the gateways about the individual "
        "flows of packets passing through them, thereby keeping them simple and avoiding complicated "
        "adaptation and recovery from various failure modes."),
 "44": ("Key to making the packet radio system work was a reliable end-end protocol that could "
        "maintain effective communication in the face of jamming and other radio interference, or "
        "withstand intermittent blackout such as caused by being in a tunnel or blocked by the local "
        "terrain."),
 "63": ("Thus, by 1985, Internet was already well established as a technology supporting a broad "
        "community of researchers and developers, and was beginning to be used by other communities "
        "for daily computer communications."),
}
FACTS = {
 "43": "Kahn 设定以黑箱（后称网关／路由器）连接各异构网络，网关不保留个别包流状态，以保持简单并避免复杂适配与故障恢复。",
 "44": "分组无线系统之关键，是能在干扰、隧道或地形遮挡造成的间歇中断下维持通信的可靠端到端协议。",
 "63": "至 1985 年 Internet 已作为支撑广泛研究与开发共同体的技术确立，并开始被其他共同体用于日常计算机通信。",
}
CLAIMS = {
 "10.4.3": ("异构互连是核心难题：Kahn 设定以「黑箱」（后称网关／路由器）连接各异构网络，网关不保留个别包流状态，以保持简单并避免复杂适配与故障恢复。", ["43"]),
 "10.4.4": ("军事场景构成需求牵引：分组无线系统之关键，是能在干扰、隧道或地形遮挡造成的间歇中断下维持通信的可靠端到端协议。", ["44"]),
 "10.6.3": ("转换之后网络进入扩容期：至 1985 年 Internet 已作为支撑广泛研究与开发共同体的技术确立，并开始被其他共同体用于日常计算机通信。", ["63"]),
}


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] 3 claims")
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
            for sub in ("10.4.3", "10.4.4", "10.6.3"):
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
                    [cid, text, "FACT", "L3", "supported", "supplement:V08-b010", NOW],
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