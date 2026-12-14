# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b005：V08.10.1.1 注册（两证据＋claim＋链）。

来源：ref 10264《A Brief History of the Internet》（Leiner et al. 1997，S1 四键命中复用；
raw_source SRC-ref:10264 已存在）。D2 型块（无全文）。
写库：单事务内动态取号（并发线撞号即重取），写后打印分配号。
"""
import sys
import duckdb

DB = r"04-现代研究文献/historical_claims.duckdb"

QUOTE1 = (
    "Due to Kleinrock\u2019s early development of packet switching theory and his focus "
    "on analysis, design and measurement, his Network Measurement Center at UCLA was "
    "selected to be the first node on the ARPANET. All this came together in September "
    "1969 when BBN installed the first IMP at UCLA and the first host computer was "
    "connected. Doug Engelbart\u2019s project on \u201cAugmentation of Human Intellect\u201d "
    "(which included NLS, an early hypertext system) at Stanford Research Institute (SRI) "
    "provided a second node."
)
QUOTE2 = (
    "Two more nodes were added at UC Santa Barbara and University of Utah. These last two "
    "nodes incorporated application visualization projects, with Glen Culler and Burton "
    "Fried at UCSB investigating methods for display of mathematical functions using "
    "storage displays to deal with the problem of refresh over the net, and Robert Taylor "
    "and Ivan Sutherland at Utah investigating methods of 3-D representations over the net."
)
FACT1 = (
    "UCLA 的网络测量中心因 Kleinrock 在包交换理论及分析、设计、测量方面的早期工作被选为 "
    "ARPANET 第一节点；1969 年 9 月 BBN 在 UCLA 安装首台 IMP；Engelbart 在 SRI 的"
    "「增强人类智能」项目提供了第二节点。"
)
FACT2 = (
    "UCSB 与 Utah 为第三、四节点，均属应用可视化研究：UCSB 的 Culler 与 Fried 研究用"
    "存储显示器显示数学函数，以处理网络上的刷新问题；Utah 的 Taylor 与 Sutherland 研究"
    "网络上的三维表示。"
)
CLAIM = (
    "首批四节点各有明确入选理由：UCLA 以 Kleinrock 的包交换理论与网络测量中心职能入选"
    "第一节点，SRI 由 Engelbart 的增强人类智能项目提供第二节点，UCSB 与 Utah 则以应用"
    "可视化研究入网。"
)

SRC = "SRC-ref:10264"
ANCHOR = "ref10264#url"


def main(apply: bool) -> int:
    con = duckdb.connect(DB)
    try:
        if not apply:
            print("[dry-run] 将写入 2 evidence + 1 claim + 2 claim_evidence")
            print("claim:", CLAIM)
            return 0
        con.execute("BEGIN TRANSACTION")
        try:
            m = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            cid = f"CL-RM-{m+1}"
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            ev1, ev2 = f"EV-SUP-{e+1:06d}", f"EV-SUP-{e+2:06d}"
            now = "2026-12-11"
            con.execute(
                "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?)",
                [ev1, SRC, ANCHOR, QUOTE1, "en", FACT1, "quote", "1969", "year", now],
            )
            con.execute(
                "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?)",
                [ev2, SRC, ANCHOR, QUOTE2, "en", FACT2, "quote", "1969", "year", now],
            )
            con.execute(
                "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level,"
                " status, created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                [cid, CLAIM, "FACT", "L3", "supported",
                 "supplement:V08-b005", now],
            )
            for ev in (ev1, ev2):
                con.execute(
                    "INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at)"
                    " VALUES (?,?,?,?)",
                    [cid, ev, "supporting", now],
                )
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
        print(f"OK claim={cid} ev={ev1},{ev2}")
        return 0
    finally:
        con.close()


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))
