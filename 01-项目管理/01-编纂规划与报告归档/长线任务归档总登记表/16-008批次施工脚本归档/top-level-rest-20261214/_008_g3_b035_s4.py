# -*- coding: utf-8 -*-
"""008-3 V64 b035 S4：NetBSD 章程八节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第4章-NetBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("THE NETBSD FOUNDATION. Bylaws of The NetBSD Foundation, Inc.[EB/OL]. "
       "[2026-12-12]. https://www.netbsd.org/foundation/bylaws.html.")

JOBS = [
    ("V64.4.8.2", "4.8-基金会执行机构", "4.8.2-会长作为法人代表.md", "CL-RM-500254",
     "会长作为法人代表：会长为基金会首席执行官，对业务与事务负一般与积极管理之责，PMC 管理的项目除外。对外代表与签署文书随 CEO 身份而来。"),
    ("V64.4.8.3", "4.8-基金会执行机构", "4.8.3-秘书的会议记录职责.md", "CL-RM-500255",
     "秘书的会议记录职责：秘书掌会议记录、法定通知、法人账簿与印章。文书与印章的保管是秘书的核心职责。"),
    ("V64.4.8.4", "4.8-基金会执行机构", "4.8.4-司库的资金保管责任.md", "CL-RM-500256",
     "司库的资金保管与报告责任：司库保管全部资金与财务记录，逐笔记录收支并在年会交代。资金与账目的责任集中于一人。"),
    ("V64.4.10.1", "4.10-商标、知识产权与基金会职责", "4.10.1-商标权属的法人持有.md",
     "CL-RM-500257",
     "商标权属的法人持有：基金会须维持尽可能强的商标，由理事会许可他方使用。权属归法人，许可权在理事会。"),
    ("V64.4.10.3", "4.10-商标、知识产权与基金会职责", "4.10.3-知识产权条款的专章.md",
     "CL-RM-500258",
     "知识产权条款的专章：章程单设知识产权一章，SIR 与版权可由理事会依宪法精神自由许可。权属与许可在此定规。"),
    ("V64.4.10.4", "4.10-商标、知识产权与基金会职责", "4.10.4-免费再分发的章程承诺.md",
     "CL-RM-500259",
     "免费再分发的章程承诺：章程定义“永久许可”为全球、不可撤销、非独占、免费（royalty free）许可，可自由复制与使用。系统须保持可自由获得与再分发。"),
    ("V64.4.12.1", "4.12-基金会财务与法人记录", "4.12.1-账簿与记录的法定要求.md",
     "CL-RM-500260",
     "账簿与记录的法定要求：基金会须保存完整账簿与记录，并留存会员、理事会与委员会的会议纪要。会议与账目皆须书面留存。"),
    ("V64.4.12.2", "4.12-基金会财务与法人记录", "4.12.2-年会上的事务交代.md",
     "CL-RM-500261",
     "年会上的事务交代：年度会员会须处理与基金会事务相关的全部事项。年会不是仪式，而是事务交代的法定场合。"),
]


def main() -> int:
    for sub, d, fn, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref11600#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b035）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t11600\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b035\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b035，DOC_MINE，NetBSD 章程复用）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:11600", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())