# -*- coding: utf-8 -*-
"""008-9 T307/T308：V40.1.1.4 入纲落块与回填收口。"""
import csv
import os

ROOT = r"D:\librebsd"
F = os.path.join(ROOT, "05-卷册大纲", "第40卷-可移植的执念：NetBSD 操作系统的历史（1993–2026）",
                 "第1章-386BSD 分叉与 NetBSD 的诞生：重新寻找 UNIX／BSD 的延续（1993–1994）",
                 "1.1-386BSD 的历史背景与技术遗产", "1.1.4-Net-2 许可争议的技术后果.md")

BLOCK = """<!-- DOC_MINE: ref11505#web -->
**网页存档**（证据等级：L3，来源：`historical_claims.duckdb.claim.CL-RM-499748`；2026-12-09 008-9 补证批 b002）

Net/2 于 1991 年 6 月由 CSRG 发布，公告称可免费再分发且无须 AT&T 或伯克利前置许可；USL 起诉后，4.4BSD 发行说明记伯克利自愿暂缓 4.4BSD-Lite；1994 年和解后伯克利与 BSDi 停止分发被指文件。署名惯例由此按伯克利四条款许可执行，其广告署名条款于 1999 年 7 月 22 日由 UC 正式删除。引文出处：Bostic K. BSD Networking Release 2 announcement[EB/OL]. 1991-07-03. http://ftp.netbsd.org/pub/NetBSD/misc/release/BSD/BSD-Net2；引文按 L3 纪律：以上为公开文献记载（官方公告与法院文书），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。
"""


def main():
    s = open(F, encoding="utf-8").read()
    assert "status: skeleton" in s and "DOC_MINE" not in s
    s = s.replace("status: skeleton", "status: filled", 1).rstrip("\n") + "\n\n" + BLOCK
    assert len(BLOCK.encode()) <= 16797
    open(F, "w", encoding="utf-8", newline="\n").write(s)
    print("tree filled; block bytes", len(BLOCK.encode()))

    sup = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "supplement", "V40.tsv")
    with open(sup, "a", encoding="utf-8", newline="\n") as fh:
        fh.write("V40.1.1.4\tcorpus_gap\t11504;11505;6197;11506;11507\tCL-RM-499748\tofficial_doc\tprimary\tD2\t"
                 "008-9-fill-b002\tsupplemented\tNet/2 许可与来源重排（TUHS Net2 页、Net/2 公告、D.N.J. 判决、4.4BSD 发行说明、FreeBSD 版权页）；"
                 "4.4BSD 发行说明 ref6197 库内已有故复用；网页快照无本地全文故 D2\n")
    print("supplement appended")

    exc = os.path.join(ROOT, "05-卷册大纲", "映射", "design", "exceptions", "V40.tsv")
    rows = list(csv.DictReader(open(exc, encoding="utf-8-sig"), delimiter="\t"))
    cols = list(rows[0].keys())
    hit = 0
    for r in rows:
        if r["subsection_id"] == "V40.1.1.4":
            assert r["status"] == "open", r
            r["status"] = "supplemented"
            r["resolution_kind"] = "doc_mine"
            r["resolution_ref"] = "DOC_MINE:ref11505#web"
            r["resolution_claim_id"] = "CL-RM-499748"
            hit += 1
    assert hit == 1
    with open(exc, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("exceptions updated")


if __name__ == "__main__":
    main()
