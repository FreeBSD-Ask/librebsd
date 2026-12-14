# -*- coding: utf-8 -*-
"""008-3 V64 b043 S4：ch7 资助科目十节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第7章-OpenBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("THE OPENBSD FOUNDATION. Foundation Activities[EB/OL]. [2026-12-13]. "
       "https://www.openbsdfoundation.org/activities.html.")

LAND = [
    ("V64.7.5.1", "7.5-基金会对项目的支持方式与范围", "7.5.1-基础设施开支的承担.md",
     "ref10063#url", "10063", "CL-RM-500344",
     "基础设施开支的承担：资助面为让项目有支撑开发的基础设施、让开发者能会面推进系统。基建与会面同列资助目的。"),
    ("V64.7.5.2", "7.5-基金会对项目的支持方式与范围", "7.5.2-电费与制冷费的支付.md",
     "ref10063#url", "10063", "CL-RM-500345",
     "电费与制冷费的支付：基金会支付主站电费与制冷费。机房的经常性开销列入法人账。"),
    ("V64.7.5.3", "7.5-基金会对项目的支持方式与范围", "7.5.3-网络与教育网会员费.md",
     "ref10063#url", "10063", "CL-RM-500346",
     "网络与教育网会员费：基金会支付 Cybera 会费，使项目直连 Internet 2。教育网会员费是长期列支科目。"),
    ("V64.7.5.4", "7.5-基金会对项目的支持方式与范围", "7.5.4-编号资源登记的年费科目.md",
     "ref10063#url", "10063", "CL-RM-500347",
     "编号资源登记的年费科目：基金会支付 ARIN 费用。IP 编号资源的年费属固定开支科目。"),
    ("V64.7.5.5", "7.5-基金会对项目的支持方式与范围", "7.5.5-机器采购与分配去向.md",
     "ref10063#url", "10063", "CL-RM-500348",
     "机器采购与分配去向：基金会采购机器分给开发者与项目基础设施。机器按需分配而非集中所有。"),
    ("V64.7.7.1", "7.7-基础设施支出", "7.7.1-主站硬件的逐年更新.md", "ref10063#url", "10063",
     "CL-RM-500349",
     "主站硬件的逐年更新：基金会逐年为主站采购硬件升级与替换件。主站硬件按年更新，非一次投入。"),
    ("V64.7.7.4", "7.7-基础设施支出", "7.7.4-主站网络费用的列支.md", "ref10063#url", "10063",
     "CL-RM-500350",
     "主站网络费用的列支：基金会支付主站网络费用。网络接入为经常性开支。"),
    ("V64.7.8.1", "7.8-黑客松与开发者活动", "7.8.1-参会差旅费用的承担.md", "ref10063#url",
     "10063", "CL-RM-500351",
     "参会差旅费用的承担：基金会为黑客松承担开发者差旅（以 h2k25 为例）。差旅按会议逐场列支。"),
    ("V64.7.14.5", "7.14-OpenBSD 基金会的长期资源治理", "7.14.5-开发者支持的开支科目.md",
     "ref10063#url", "10063", "CL-RM-500352",
     "开发者支持的开支科目：基金会单列开发者支持的开支。支援开发者是独立科目，不与基建混列。"),
    ("V64.7.14.2", "7.14-OpenBSD 基金会的长期资源治理", "7.14.2-筹款年度的结算公布.md",
     "ref10063#url", "10063", "CL-RM-500353",
     "筹款年度的结算公布：2024 年筹款活动收到新捐款 380 653 美元。年度结算按活动公布具体金额。"),
]


def main() -> int:
    for sub, d, fn, anchor, rid, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b043）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b043\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b043，DOC_MINE，openbsdfoundation.org activities 页）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", f"ref:{rid}", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())