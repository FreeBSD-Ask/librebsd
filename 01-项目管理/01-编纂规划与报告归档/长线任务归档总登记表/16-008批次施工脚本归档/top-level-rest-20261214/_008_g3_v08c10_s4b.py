# -*- coding: utf-8 -*-
"""008-3 V08 ch10.5 S4：10.5.1/10.5.2/10.5.4/10.5.5 落树（b008，ref10264，D2）。"""
import io

BASE = "05-卷册大纲/第08卷-UNIX 技术专题史（1969–1989）/第10章-ARPANET、网络研究共同体与 Internetting（1969–1983）/10.5-Internetting 研究：Kahn 与 Cerf 的问题设定（1973–1974）"
BIB = ("LEINER B M, CERF V G, CLARK D D, et al. A Brief History of the Internet[EB/OL]. "
       "(1997)[2026-11-12]. https://www.internetsociety.org/internet/history-internet/"
       "brief-history-internet/.")
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
SUMS = {
    "10.5.1": "简史记问题设定：网际互连以多个独立异构网络互连为起点，开放架构思想由 Kahn 1972 年抵 DARPA 后提出，独立成「Internetting」计划。",
    "10.5.2": "简史记两位发起人合作：Kahn 与 Cerf 形成基本思路——进程间通信视为长字节流、以位置标识字节、用滑动窗口与累计确认实现流控。",
    "10.5.4": "简史记共识形成：Cerf/Kahn 论文的单一 TCP 经实现检验后拆分为 IP 与 TCP，并为无需 TCP 的应用加 UDP。",
    "10.5.5": "简史记资助接续：DARPA 向斯坦福、BBN、UCL 下达三张实现合同，斯坦福团队约一年做出可互操作的三种 TCP 实现。",
}
FILES = {
    "10.5.1": "10.5.1-网际互连这项研究究竟要解决什么？.md",
    "10.5.2": "10.5.2-两位发起人的合作.md",
    "10.5.4": "10.5.4-论文发表之后形成共识.md",
    "10.5.5": "10.5.5-课题计划的资助接续.md",
}
CMAP = {"10.5.1": "CL-RM-500023", "10.5.2": "CL-RM-500024", "10.5.4": "CL-RM-500025", "10.5.5": "CL-RM-500026"}
NEVS = {"10.5.1": "EV-SUP-005948／005949", "10.5.2": "EV-SUP-005950", "10.5.4": "EV-SUP-005951", "10.5.5": "EV-SUP-005952"}


def main() -> int:
    for sub, cid in CMAP.items():
        md = f"{BASE}/{FILES[sub]}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t and "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref10264#url -->\n**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V8 补证批 b008）\n\n"
               f"{SUMS[sub]}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V08.tsv", "a", encoding="utf-8", newline="\n").write(
            f"V08.{sub}\tcorpus_gap\t10264\t{cid}\tacademic_work\tprimary\tD2\tsupp-V08-b008\tsupplemented\t联网查证：（2026-12-12 V8 补证批 b008，DOC_MINE D2，Leiner 等互联网简史）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V08.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"V08.{sub}\t"):
                c = ln.split("\t"); assert c[4] == "open"
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:10264", cid
                lines[i] = "\t".join(c); hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid, NEVS[sub])
    return 0


if __name__ == "__main__":
    sys_exit = main()
    raise SystemExit(sys_exit)
