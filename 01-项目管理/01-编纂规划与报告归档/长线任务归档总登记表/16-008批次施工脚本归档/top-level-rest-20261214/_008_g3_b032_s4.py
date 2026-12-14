# -*- coding: utf-8 -*-
"""008-3 V64 b032 S4：基金会章程四节＋商标条款五节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第2章-FreeBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_BY = ("FREEBSD FOUNDATION. The FreeBSD Foundation By-Laws[PDF]. (2015-12)[2026-12-13]. "
          "https://freebsdfoundation.org/wp-content/uploads/2015/12/FoundationBylaws-1.pdf.")
BIB_TM = ("FREEBSD FOUNDATION. Trademark Usage Terms and Conditions[EB/OL]. (2026-05-13)[2026-12-13]. "
          "https://freebsdfoundation.org/legal-documentation/trademark-usage-terms-and-conditions/.")

JOBS = [
    ("V64.2.3.1", "2.3-基金会的法人性质与理事会", "2.3.1-科罗拉多的法律适用.md",
     "ref11601#url", BIB_BY, "CL-RM-500213",
     "科罗拉多的法律适用：基金会章程自述为科罗拉多非营利公司，注册办公室位于科罗拉多州。解释准据由此可辨，章程解释以科罗拉多州法为框架。"),
    ("V64.2.3.2", "2.3-基金会的法人性质与理事会", "2.3.2-理事会的一人一票.md",
     "ref11601#url", BIB_BY, "CL-RM-500214",
     "理事会的一人一票：董事会以出席并表决的多数董事行为为董事会行为。表决不按出资加权——公益法人的标准安排，出资额不换来表决权重。"),
    ("V64.2.3.3", "2.3-基金会的法人性质与理事会", "2.3.3-执行委员会的授权边界.md",
     "ref11601#url", BIB_BY, "CL-RM-500215",
     "执行委员会的授权边界：执行委员会虽可行使董事会全部权力，但不得授权分配、选举或罢免董事、修订组织大纲或章程、批准合并或处置实质全部财产。六项保留条款划出执行委员会与理事会的边界。"),
    ("V64.2.3.4", "2.3-基金会的法人性质与理事会", "2.3.4-年度例会的固定日.md",
     "ref11601#url", BIB_BY, "CL-RM-500216",
     "年度例会的固定日：年度例会定于每年四月第一个周一上午十时，遇法定假日顺延。例会日期被写成固定条款，选举与事务随之排定。"),
    ("V64.2.11.1", "2.11-基金会与 FreeBSD 商标", "2.11.1-商标持有人的登记.md",
     "ref11603#url", BIB_TM, "CL-RM-500217",
     "商标持有人的登记：基金会持有 FreeBSD 文字标记、POWER TO SERVE 等商标，并在美国及其他国家登记使用。权属单一，商标登记在基金会名下。"),
    ("V64.2.11.2", "2.11-基金会与 FreeBSD 商标", "2.11.2-许可授予的独占权.md",
     "ref11603#url", BIB_TM, "CL-RM-500218",
     "商标许可由基金会独占授予：基金会代表项目执行合同、许可与其他法律安排（包括授予商标许可），并可自主决定授予或拒绝、随时撤回。项目侧不另设授权口。"),
    ("V64.2.11.3", "2.11-基金会与 FreeBSD 商标", "2.11.3-商用许可的书面前置.md",
     "ref11603#url", BIB_TM, "CL-RM-500219",
     "商用许可的书面前置：在海报、手册、标牌、网站、杂志或书籍等商用营销材料中使用商标，须先获基金会明示书面许可。许可是商用使用的硬门槛，且可被随时撤回。"),
    ("V64.2.11.4", "2.11-基金会与 FreeBSD 商标", "2.11.4-商标与产品命名的边界.md",
     "ref11603#url", BIB_TM, "CL-RM-500220",
     "商标与产品命名的边界：商标只作形容词加通用名词使用（如 FreeBSD operating system），不得作名词、动词、复数或物主形，不得组合或分割。边界划在命名层——商标不与产品名混用。"),
    ("V64.2.11.5", "2.11-基金会与 FreeBSD 商标", "2.11.5-个人使用的豁免范围.md",
     "ref11603#url", BIB_TM, "CL-RM-500221",
     "个人使用的豁免范围：非商业基础上的自制 T 恤、贴纸与帽子可免许可用于亲友家人。豁免以不收取对价为界，且此类物品不得出售。"),
]


def main() -> int:
    for sub, d, fn, anchor, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b032）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11601" if "ref11601" in anchor else "11603"
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b032\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b032，DOC_MINE，基金会章程 PDF／商标条款）\n")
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