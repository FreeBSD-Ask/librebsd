# -*- coding: utf-8 -*-
"""008-3 V16 b018 S3：glibc / binutils 官方页六节补证（ref11568/11569，D2）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500068  # 水位锁 dg3-b018-v16 预留段 500066—500085；500066/500067 被他线抢写，本批自 500068 起

Q321 = ("The GNU C Library project provides the core libraries for the GNU system and GNU/Linux "
        "systems, as well as many other systems that use Linux as the kernel.")
Q322 = "The project was started circa 1988 and is more than 30 years old."
Q323 = ("These libraries provide critical APIs including ISO C11, POSIX.1-2008, BSD, OS-specific "
        "APIs and more.")
Q326 = ("The project was started circa 1988 and is more than 30 years old. You can see the complete "
        "project release history on the wiki.")
Q331 = ("The GNU Binutils are a collection of binary tools. The main ones are: ld - the GNU linker. "
        "as - the GNU assembler. gold - a new, faster, ELF only linker.")
Q332 = ("Most of these programs use BFD, the Binary File Descriptor library, to do low-level "
        "manipulation. Many of them also use the opcodes library to assemble and disassemble "
        "machine instructions. The binutils have been ported to most major Unix variants as well as "
        "Wintel systems, and their main reason for existence is to give the GNU system (and "
        "GNU/Linux) the facility to compile and link programs.")

JOBS = [
    # (subsection, raw_source, anchor, quote, event_date, fact, claim)
    ("V16.3.2.1", "SRC-ref:11568", "url:sourceware.org/glibc/", Q321, "2026",
     "glibc 项目为 GNU 系统与 GNU/Linux 系统提供核心库，服务范围亦及于以 Linux 为内核的许多其他系统。",
     "函数库是系统的基座组件：glibc 项目为 GNU 系统与 GNU/Linux 系统提供核心库，其服务范围亦及于以 Linux 为内核的许多其他系统——“基座”地位由项目官方自述确认。"),
    ("V16.3.2.2", "SRC-ref:11568", "url:sourceware.org/glibc/", Q322, "1988",
     "glibc 项目起步于 1988 年前后（circa 1988），官方页自述项目已存在三十余年。",
     "函数库工程起步于 1988 年前后：glibc 官方项目页自述项目起步于 1988 年前后、已逾三十年，起步年份的口径以官方页的 circa 表述为准。"),
    ("V16.3.2.3", "SRC-ref:11568", "url:sourceware.org/glibc/", Q323, "2026",
     "glibc 提供 ISO C11、POSIX.1-2008、BSD 与操作系统特定 API 等关键接口。",
     "核心库覆盖标准与方言接口：glibc 提供 ISO C11、POSIX.1-2008、BSD 与操作系统特定 API 等关键接口，覆盖面构成系统兼容性的保证。"),
    ("V16.3.2.6", "SRC-ref:11568", "url:sourceware.org/glibc/", Q326, "2026",
     "glibc 官方页自述项目起步年份与年岁，并指引完整项目发行史见项目 wiki。",
     "库史叙述以项目官方页为出处：起步年份与发行史由项目官方页及其 wiki 发行史页承担，官方文档口径与全卷的出处层级一致。"),
    ("V16.3.3.1", "SRC-ref:11569", "url:sourceware.org/binutils/", Q331, "2026",
     "GNU Binutils 为一套二进制工具集，主干为 ld 链接器、as 汇编器与 gold（仅 ELF 的新式更快链接器）。",
     "二进制工具成套供给：GNU Binutils 以 ld 链接器、as 汇编器与 gold（仅 ELF 的较新较快链接器）为主干，连同归档、符号、目标文件处理等工具成套提供，成套化补齐了工具链的底层。"),
    ("V16.3.3.2", "SRC-ref:11569", "url:sourceware.org/binutils/", Q332, "2026",
     "binutils 多数程序经 BFD 库做低层操作、经 opcodes 库汇编与反汇编机器指令；其存在的首要理由是让 GNU 系统（与 GNU/Linux）具备编译和链接程序的能力。",
     "底层工具位于工具链最下端：binutils 多数程序经 BFD 库做低层二进制操作、经 opcodes 库汇编与反汇编机器指令，其存在的首要理由即是为 GNU 系统（与 GNU/Linux）提供编译与链接程序的能力。"),
]

SOURCES = [
    ("SRC-ref:11568", "The GNU C Library - 官方项目页", "https://sourceware.org/glibc/", "2026",
     "source_tier=primary（项目官方页，项目自身对设计与历史的权威自述）",
     "项目官方自我描述；起步年份与接口范围可与其他官方文档互证"),
    ("SRC-ref:11569", "GNU Binutils - 官方项目页", "https://sourceware.org/binutils/", "2026",
     "source_tier=primary（项目官方页，项目自身对工具构成的权威自述）",
     "项目官方自我描述；工具清单与发行版本可与其他官方文档互证"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            for sid, title, url, sdate, basis, rationale in SOURCES:
                con.execute(
                    "INSERT INTO raw_source (source_id,namespace,source_db,source_table,local_pk,"
                    "title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,"
                    "first_hand,contemporary,retrospective,provenance_url,acquired_at,"
                    "acquisition_method,reliability_grade,reliability_rationale,banned_source,"
                    "doubt_flag,legacy_status,created_at,updated_at,locator_kind,local_path,"
                    "date_certainty) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                     "references", sid.split(":")[1], title, "official_doc", "web", 3, basis,
                     sdate, "year", True, True, False, url, NOW, "web_supplement", "A",
                     rationale, False, False, None, NOW, NOW, "catalog_only",
                     "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", "unknown"],
                )
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for i, (sub, src, anchor, q, edate, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", edate, "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V16-b018", NOW],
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
