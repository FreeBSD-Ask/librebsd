# -*- coding: utf-8 -*-
"""008-3 V08 ch10.1 S4：10.1.2—10.1.5 落树＋两台账（claim 号由注册脚本输出后填）。

用法：python script/_008_g3_v08c10_s4.py <claim_map.json>
claim_map.json = {"10.1.2": ["CL-RM-...", ["EV-...","EV-..."]], ...}
"""
import io
import json
import sys

BASE = "05-卷册大纲/第08卷-UNIX 技术专题史（1969–1989）/第10章-ARPANET、网络研究共同体与 Internetting（1969–1983）/10.1-ARPANET 的四节点：UCLA、SRI、UCSB 与 Utah（1969）"
BIB = ("LEINER B M, CERF V G, CLARK D D, et al. A Brief History of the Internet[EB/OL]. "
       "(1997)[2026-11-12]. https://www.internetsociety.org/internet/history-internet/"
       "brief-history-internet/.")
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")

SUMS = {
    "10.1.2": "简史记接入分工：IMP 为承担转发的分组交换机，1968 年 12 月 DARPA 将研制合同授予 Frank Heart 领导的 BBN 团队；1969 年 9 月首台 IMP 在 UCLA 装机并与首台主机接通。",
    "10.1.3": "简史记建设分工：BBN 团队研制 IMP 并有 Bob Kahn 参与总体架构，Roberts 与 Howard Frank 的 Network Analysis Corporation 设计优化拓扑与经济性，Kleinrock 的 UCLA 团队承担网络测量系统。",
    "10.1.4": "简史记首批应用：1972 年电子邮件成为首个热门应用，3 月 Ray Tomlinson 在 BBN 写出基本收发软件，7 月 Roberts 写出首个邮件工具；此后十年邮件为最大网络应用。",
    "10.1.5": "简史记四节点收官：1969 年底四台主机连成初始 ARPANET；早期研究同时覆盖底层网络与网络利用两个方向，此传统延续至今。",
}
FILES = {
    "10.1.2": "10.1.2-主机与接口机两段对接.md",
    "10.1.3": "10.1.3-建设进度的协调分工.md",
    "10.1.4": "10.1.4-首批应用渐次出现.md",
    "10.1.5": "10.1.5-四节点网络成为后续建设的重要样板.md",
}


def block(cid: str, summary: str) -> str:
    return (
        "<!-- DOC_MINE: ref10264#url -->\n"
        f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
        "2026-12-11 V8 补证批 b005）\n\n"
        f"{summary}引文出处：{BIB}；{DISC}\n"
    )


def main() -> int:
    cmap = json.load(open(sys.argv[1], encoding="utf-8"))
    for sub, (cid, evs) in cmap.items():
        md = f"{BASE}/{FILES[sub]}"
        with io.open(md, encoding="utf-8") as f:
            t = f.read()
        assert "<!-- DOC_MINE" not in t, f"{sub} 已有块"
        assert "status: skeleton" in t, f"{sub} YAML 非 skeleton"
        t = t.replace("status: skeleton", "status: filled", 1)
        t = t.rstrip("\n") + "\n\n" + block(cid, SUMS[sub]) + "\n"
        with io.open(md, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        # 补证台账
        sup = "05-卷册大纲/映射/design/supplement/V08.tsv"
        row = (f"V08.{sub}\tcorpus_gap\t10264\t{cid}\tacademic_work\tprimary\tD2\t"
               f"supp-V08-b005\tsupplemented\t联网查证：（2026-12-11 V8 补证批 b005，"
               f"DOC_MINE D2，Leiner 等互联网简史）\n")
        with io.open(sup, "a", encoding="utf-8", newline="\n") as f:
            f.write(row)
        # 例外台账
        exc = "05-卷册大纲/映射/design/exceptions/V08.tsv"
        with io.open(exc, encoding="utf-8") as f:
            lines = f.read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"V08.{sub}\t"):
                cols = ln.split("\t")
                assert cols[4] == "open", (sub, cols[4])
                cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:10264", cid
                lines[i] = "\t".join(cols)
                hit += 1
        assert hit == 1, (sub, hit)
        with io.open(exc, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))
        print(f"landed {sub} {cid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
