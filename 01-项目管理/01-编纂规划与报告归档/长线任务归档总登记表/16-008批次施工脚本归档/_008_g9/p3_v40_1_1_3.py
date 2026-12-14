# -*- coding: utf-8 -*-
"""008-9 T307/T308：V40.1.1.3 入纲落块与回填收口。"""
import csv
import os

ROOT = r"D:\librebsd"
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.1-386BSD 的历史背景与技术遗产", "1.1.3-386BSD 补丁流的积累与缺陷.md")

BLOCK = """<!-- DOC_MINE: ref11494#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.CL-RM-499731`；2026-12-09 008-9 补证批 b001）

386BSD 0.1 公告明言官方与非官方两套补丁体系并指向 ROADMAP 文件；1993 年 386bsd 邮件列表 FAQ 记非官方 patchkit 可自多个匿名 FTP 源取得，并设两个邮件列表分司 patchkit 讨论与补丁提交；386BSD 1.0 的 CONTRIB.TXT 把非官方 FAQ、patchkit 与 bug 清单记在 Jordan Hubbard、Terry Lambert、Nate Williams 名下；FreeBSD 文档存档列有 386BSD Patch Kit 补丁贡献者名录。引文出处：Jolitz W F. Announcing 386BSD Release 0.1[EB/OL]. comp.unix.bsd, 1992-07-19. https://www.krsaborio.net/bsd/research/1992/0719.htm；引文按 L3 纪律：以上为公开文献记载（官方公告与同时代 FAQ），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""


def main():
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s
    assert "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    assert not os.path.exists(sup)
    with open(sup, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("subsection_id\tkind\tref_id\tclaim_id\tsource_type\ttier\tblock_type\tbatch\tstatus\tnote\n")
        fh.write("V40.1.1.3\tcorpus_gap\t11493;11494;11495;11496;11497\tCL-RM-499731\tofficial_doc\tprimary\tD2\t"
                 "008-9-fill-b001\tsupplemented\t386BSD patchkit 五来源（TUHS 公告索引、Jolitz 0.1 公告、386bsd CONTRIB.TXT、"
                 "386bsd FAQ、FreeBSD 手册存档）；网页快照无本地全文故 D2；四键查重未见同 URL\n")
    print("supplement/V40.tsv created")

    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.1.3":
            assert r["status"] == "open", r
            r["status"] = "supplemented"
            r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref11494#web"
            r["resolution_claim_id"] = "CL-RM-499731"
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("exceptions updated")


if __name__ == "__main__":
    main()
