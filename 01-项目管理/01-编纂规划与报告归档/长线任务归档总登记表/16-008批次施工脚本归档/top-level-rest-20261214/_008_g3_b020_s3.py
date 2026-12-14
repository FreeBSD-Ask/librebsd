# -*- coding: utf-8 -*-
"""008-3 V16 b020 S3：Emacs 1981 论文四节补证（ref5818 首用，D2；先修迁移占位源行）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-12"
BASE_ID = 500093  # 水位锁 dg3-b020-v16 预留段 500093—500102
SRC = "SRC-ref:5818"
ANCHOR = "url:www.gnu.org/software/emacs/emacs-paper.html"
MD_PATH = ("04-现代研究文献/03-文献下载/01-pdf/11-综合/"
           "nd_EMACS_The_Extensible,_Customizable_Display_Editor.md")

Q363 = ("A complex program is much easier to learn if it can answer questions about how to use it. "
        "When the program is customizable, it is important for the answers to reflect any "
        "customization that has been done. The easiest way to do this is for questions to be "
        "answered based on the same tables and data structures that control the functioning of the "
        "system. In EMACS, these include the command dispatch table and the loaded libraries.")
Q364 = ("A coherent set of new and redefined functions can be bound into a library so that the user "
        "can load them together conveniently. Libraries enable users to publish and share their "
        "extensions, which then become effectively part of the basic system. By this route, many "
        "people can contribute to the development of the system, for the most part without "
        "interfering with each other.")
Q365 = ("Extensibility means that the user can add new editing commands or change old ones to fit "
        "his editing needs, while he is editing. EMACS is written in a modular fashion, composed "
        "of many separate and independent functions. The user extends EMACS by adding or replacing "
        "functions, writing their definitions in the same language that was used to write the "
        "original EMACS system.")
Q366 = ("EMACS is available for distribution to sites running the Digital Equipment Corporation "
        "Twenex (`Tops-20') operating system. It is distributed on a basis of communal sharing, "
        "which means that all improvements must be given back to me to be incorporated and "
        "distributed. Those who are interested should contact me. Further information about how "
        "EMACS works is available in the same way.")

JOBS = [
    ("V16.3.6.3", Q363,
     "EMACS 的自文档以控制系统运行的同一批表与数据结构为据（命令分派表与已装载库），文档与实现同源。",
     "环境具备自举能力：EMACS 的自文档以控制系统运行的同一批表与数据结构为据（命令分派表与已装载库），文档与实现同源——自举的完成是工程独立的标志。"),
    ("V16.3.6.4", Q364,
     "新定义与重定义的函数可束为库，用户以库为单位发布共享扩展，使其实际成为基本系统的一部分；许多人由此互不干扰地为系统开发做贡献。",
     "配套降低贡献门槛：新定义与重定义的函数可束为库，用户以库为单位发布共享扩展，使其实际成为基本系统的一部分——经由这条路径，许多人得以互不干扰地为系统开发做贡献。"),
    ("V16.3.6.5", Q365,
     "EMACS 由许多独立函数模块化构成，用户以与原始系统相同的语言编写函数定义来扩展功能。",
     "环境对贡献者设门槛：扩展以「用与原始系统相同的语言编写函数定义」为实用方法——模块化的函数结构是贡献的入口条件，贡献者须掌握该系统语言。"),
    ("V16.3.6.6", Q366,
     "1981 年论文自述 EMACS 按「共同分享」基础发行，一切改进须回交作者纳入发行。",
     "配套叙述以发行文书为据：1981 年论文自述 EMACS 按「共同分享」基础发行，一切改进须回交作者纳入发行——回交流程与发行面由当事人一手文书固定。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            con.execute(
                "UPDATE raw_source SET title=?, provenance_url=?, source_date=?, date_precision=?,"
                " tier_basis=?, first_hand=?, contemporary=?, retrospective=?, reliability_grade=?,"
                " reliability_rationale=?, local_path=?, locator_kind=?, updated_at=? WHERE source_id=?",
                ["EMACS: The Extensible, Customizable Display Editor",
                 "https://www.gnu.org/software/emacs/emacs-paper.html", "1981", "year",
                 "source_tier=primary（EMACS 作者 Stallman 1981 年 ACM 会议论文，当事人一手记载）",
                 True, True, False, "A",
                 "当事人对自身系统的设计与历史的一手叙述；设计细节可与后续手册互证",
                 MD_PATH, "catalog_only", NOW, SRC],
            )
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            out = []
            for i, (sub, q, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{BASE_ID + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, SRC, ANCHOR, q, "en", fact, "quote", "1981", "year", NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L4", "supported", "supplement:V16-b020", NOW],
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
