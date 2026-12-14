# -*- coding: utf-8 -*-
"""008-3 V08 第10章补证批 b006：S2 登记 ref（IMP 回顾论文）＋S3 五 claim＋六证据。

来源：The ARPANET IMP Program: Retrospective and Resurrection（The IMP Software Guys，
2013-12-02 draft；bitsavers PDF 已归档 03-文献下载/01-pdf，sha256 14dee235…）。
source_type=talk_interview（事后追述），L4。
"""
import sys
import duckdb

REF_DB = r"04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
PDF = "04-现代研究文献/03-文献下载/01-pdf/20261212_IMPSoftwareGuys_ARPANETIMPProgramRetrospective.pdf"
SHA = "14dee2359d48a76511d1498e0406f31e75f44dc57951d036b914cf5319d4ea12"
SIZE = 1303754
URL = ("https://bitsavers.org/pdf/bbn/imp/"
       "The_ARPANET_IMP_Program_-_Retrospective_and_Resurrection_201312.pdf")
BIB = ("IMP SOFTWARE GUYS. The ARPANET IMP Program: Retrospective and Resurrection"
       f"[EB/OL]. (2013-12-02)[2026-12-12]. {URL}.")
NOW = "2026-12-12"

QUOTES = {
    "q1": ("Shortly before the due date for BBN\u2019s proposal [BBN68] to ARPA, Will Crowther "
           "was added to the team as another (more senior) software person; and after BBN was "
           "awarded the contract, Ben Barker was added as a hardware designer and Bernie Cosell "
           "as a third software person. BBN was awarded to IMP development contract with a "
           "start date of January 1, 1969."),
    "q2": ("Barker and Ornstein developed BBN\u2019s modifications to the Honeywell 516 computer "
           "to adapt it for the ARPANET IMP function."),
    "q3": ("As the physical permutations of the IMP have continued to increase, we have clung to "
           "the idea that the program should be identical in all IMPs, allowing an IMP to reload "
           "its program from a neighboring IMP and providing other considerable advantages."),
    "q4": ("In addition \u201creliability code\u201d was developed to allow a Pluribus IMP to keep "
           "functioning as a packet switch in the face of various bits of its hardware failing, "
           "such as a processor or memory [Katsuki78, Walden11 pp. 534-538]. This was so "
           "successful there was no simple off switch for the machine; a program had to be run to "
           "shut parts of the machine down faster than the machine could \u201cfix itself\u201d and "
           "keep running."),
    "q5": ("Over the first eight months of 1969, Cosell, Crowther, and Walden developed the "
           "IMP\u2019s program, and Barker and Ornstein developed BBN\u2019s modifications to the "
           "Honeywell 516 computer to adapt it for the ARPANET IMP function. Heart and Kahn "
           "interacted in various useful ways with the hands-on developers."),
    "q6": ("More generally, many of the technology approaches originally demonstrated in the "
           "ARPANET have become part of the DNA of modern data communications (e.g., the "
           "Internet): dynamic routing, operation without central control, packet flow control "
           "and reliable transmission, its operating philosophy, its engineering approach to "
           "standards, etc.)."),
}
FACTS = {
    "q1": "合同自 1969 年 1 月 1 日起算授予 BBN；签约前后团队按硬件与软件分工扩充（Crowther、Barker、Cosell 相继加入）。",
    "q2": "BBN 的 Barker 与 Ornstein 改装 Honeywell 516 计算机，使其承担 ARPANET 接口机功能。",
    "q3": "IMP 程序坚持在所有 IMP 中保持同一版本，使一台 IMP 可从相邻 IMP 重载程序，作为恢复手段。",
    "q4": "Pluribus 型 IMP 发展出可靠代码，使分组交换机在处理器或内存等硬件失效时仍能工作，可用性高到须专门程序才能停机。",
    "q5": "1969 年头八个月，Cosell、Crowther、Walden 写 IMP 程序，Barker 与 Ornstein 改装 516；Heart 与 Kahn 与一线开发者多方互动。",
    "q6": "ARPANET 中演示的技术方法（动态路由、无中央控制、分组流控制、可靠传输及标准工程方法）已成为现代数据通信的基因。",
}
CLAIMS = {
    "10.2.1": ("接口机合同是工程管理的样本：合同自 1969 年 1 月 1 日起算授予 BBN，签约前后团队按硬件与软件分工扩充（Crowther、Barker、Cosell 相继加入）。", ["q1"]),
    "10.2.2": ("分组交换以专用硬件实现：IMP 程序最初为改装过的 Honeywell 516 计算机而写，BBN 的改装使 516 承担 ARPANET 接口机的分组交换功能。", ["q2"]),
    "10.2.3": ("接口机的可靠性设计兼顾冗余与故障恢复：所有 IMP 装载同一程序，使一台 IMP 可从相邻 IMP 重载程序；Pluribus 型 IMP 的可靠代码更使分组交换机在处理器或内存失效时继续工作。", ["q3", "q4"]),
    "10.2.4": ("资助方与承包方保持协作关系：BBN 的 IMP 团队与 ARPA 的 Kahn 在开发过程中多方互动，软硬件开发者各司其职。", ["q5"]),
    "10.2.5": ("接口机的工程遗产可供评价：ARPANET 中演示的技术方法——动态路由、无中央控制的运行、分组流控制与可靠传输、其运行哲学与标准工程方法——已成为现代数据通信的基因。", ["q6"]),
}


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run] ref + raw_source + 5 claims + 6 evidence")
        return 0
    # S2：references 登记
    rdb = duckdb.connect(REF_DB)
    try:
        rdb.execute("BEGIN TRANSACTION")
        try:
            m = rdb.execute("SELECT COALESCE(MAX(CAST(id AS INTEGER)),0) FROM \"reference\"").fetchone()[0]
            rid = f"{m+1}"
            rdb.execute(
                "INSERT INTO \"reference\" (id, title, author, year, format, file_path, filename,"
                " sha256, file_size, bibliography_entry, source_url, download_date, status,"
                " source_tier, language, page_count, created_at, updated_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [rid, "The ARPANET IMP Program: Retrospective and Resurrection",
                 "The IMP Software Guys", 2013, "pdf", PDF, PDF.split("/")[-1], SHA, SIZE,
                 BIB, URL, NOW, "kaoju_new", "primary", "en", 18, NOW, NOW],
            )
            rdb.execute("COMMIT")
        except Exception:
            rdb.execute("ROLLBACK")
            raise
    finally:
        rdb.close()
    print(f"ref registered id={rid}")

    # S3：claim DB
    cdb = duckdb.connect(CLM_DB)
    try:
        cdb.execute("BEGIN TRANSACTION")
        try:
            cdb.execute(
                "INSERT INTO raw_source (source_id, namespace, source_db, source_table, local_pk,"
                " title, source_type, source_layer, tier_basis, source_date, date_precision,"
                " author, first_hand, contemporary, retrospective, provenance_url, acquired_at,"
                " acquisition_method, reliability_grade, banned_source, local_path, created_at,"
                " updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [f"SRC-ref:{rid}", "ref",
                 "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                 "references", rid, "The ARPANET IMP Program: Retrospective and Resurrection",
                 "talk_interview", 4,
                 "source_tier=primary；IMP 软件组 2013 年回顾（当事人事后追述）",
                 "2013-12-02", "day", "The IMP Software Guys", True, False, True,
                 URL, NOW, "web_supplement", "A", False, PDF, NOW, NOW],
            )
            m = cdb.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(claim_id,7) AS INTEGER)),0) "
                "FROM claim WHERE claim_id LIKE 'CL-RM-%'"
            ).fetchone()[0]
            e = cdb.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for sub in ("10.2.1", "10.2.2", "10.2.3", "10.2.4", "10.2.5"):
                text, qkeys = CLAIMS[sub]
                m += 1
                cid = f"CL-RM-{m}"
                evs = []
                for qk in qkeys:
                    e += 1
                    ev = f"EV-SUP-{e:06d}"
                    cdb.execute(
                        "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang,"
                        " fact_text, evidence_kind, event_date, event_date_precision, created_at)"
                        " VALUES (?,?,?,?,?,?,?,?,?,?)",
                        [ev, f"SRC-ref:{rid}", f"ref{rid}#url", QUOTES[qk], "en", FACTS[qk],
                         "quote", "1969", "year", NOW],
                    )
                    evs.append(ev)
                cdb.execute(
                    "INSERT INTO claim (claim_id, claim_text, claim_type, evidence_level, status,"
                    " created_by, created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, text, "FACT", "L4", "supported", "supplement:V08-b006", NOW],
                )
                for ev in evs:
                    cdb.execute(
                        "INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at)"
                        " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                    )
                out.append((sub, cid, evs))
            cdb.execute("COMMIT")
        except Exception:
            cdb.execute("ROLLBACK")
            raise
    finally:
        cdb.close()
    for sub, cid, evs in out:
        print(f"{sub}\t{cid}\t{','.join(evs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))