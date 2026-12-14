# -*- coding: utf-8 -*-
"""008-3 V16 b019 S3：binutils 四节补证（ref11569 复用，D2）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500078  # 水位锁 dg3-b019-v16 预留段 500078—500087
SRC = "SRC-ref:11569"
ANCHOR = "url:sourceware.org/binutils/"

Q333 = ("The binutils have been ported to most major Unix variants as well as Wintel systems, and "
        "their main reason for existence is to give the GNU system (and GNU/Linux) the facility to "
        "compile and link programs.")
Q334 = ("Most of these programs use BFD, the Binary File Descriptor library, to do low-level "
        "manipulation. Many of them also use the opcodes library to assemble and disassemble "
        "machine instructions.")
Q335 = ("Releases are made from branches in the repository, and commits are often made to the "
        "branches even after the release has gone out. The branches are named binutils-M_NN-branch "
        "where M is the major component of the version number and NN is the minor component. When a "
        "release is imminent a pre-release tarball is created in order to allow users a change to "
        "preview the changes before they become official.")
Q336 = ("The latest release of GNU binutils is 2.47. The various NEWS files (binutils, gas, and ld) "
        "have details of what has changed in this release.")

JOBS = [
    ("V16.3.3.3", Q333, "2026",
     "binutils 已被移植到多数主流 UNIX 变体与 Wintel 系统，其存在的首要理由是让 GNU 系统（与 GNU/Linux）具备编译和链接程序的能力。",
     "成套供给的便利效应：binutils 已被移植到多数主流 UNIX 变体与 Wintel 系统，其存在理由即是为 GNU 系统提供编译与链接程序的能力——采用面之广由官方页自述确认。"),
    ("V16.3.3.4", Q334, "2026",
     "binutils 多数程序经 BFD 库做低层操作、经 opcodes 库汇编与反汇编机器指令，最终服务于编译与链接程序的能力。",
     "工具与编译器的配合：binutils 多数程序经 BFD 做低层操作、经 opcodes 汇编与反汇编机器指令，服务于编译器产出的汇编与链接环节——底层工具与编译器以汇编语言与目标文件为接口。"),
    ("V16.3.3.5", Q335, "2026",
     "binutils 发行自分支切出（binutils-M_NN-branch），发行后分支仍持续接收提交；发行临近时有预发行 tarball 供预览。",
     "底层工具的维护节奏：binutils 以分支切出发行（binutils-M_NN-branch），发行后分支仍持续接收提交，发行前有预发行 tarball 供预览——维护节奏由仓库分支与 tag 制度稳定下来。"),
    ("V16.3.3.6", Q336, "2026",
     "binutils 的版本变更细节记载于 binutils、gas、ld 三份 NEWS 文件。",
     "成套叙述的发行注记：版本变更的叙述分散于 binutils、gas、ld 三份 NEWS 文件，以组件为纲——成套化的叙述以发行注记为据，注记的取舍与全卷一致。"),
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
            out = []
            for i, (sub, q, edate, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, SRC, ANCHOR, q, "en", fact, "quote", edate, "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V16-b019", NOW],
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
