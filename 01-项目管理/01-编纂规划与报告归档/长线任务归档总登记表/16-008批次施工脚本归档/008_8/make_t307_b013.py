"""T307 补块批 13 输入构建（V06，跨三个邮件库，2026-12-08）。

每库一套 narr／claim_map／candidates（outline_writer 单次只认一个 --lib）。
"""

import glob
import io
import json
import os

ROOT = "05-卷册大纲"
VOL_GLOB = os.path.join(ROOT, "第06卷-*")

BLOCKS = [
    # lib, pk, claim_id, level, host 前缀, 叙述（批 t307-g8-b013）
    ("freebsd-fs", "1213271", "CL-RM-322118", "L3", "2.4.5-",
     "Robert Watson 回软更新与日志之问：推荐 Seltzer 等在 USENIX 2000 的论文，该文比较日志化与软更新的语义与性能。"),
    ("freebsd-net", "1496181", "CL-RM-298688", "L4", "2.4.2-",
     "Kenjiro Cho 将其 ALTQ/CBQ 到用户态 ppp 的移植发 0.1 快照供 USENIX 讨论：因 ppp 瓶颈在串行链路，"
     "队列在 ppp 程序内实现，支持 CBQ、面向拨号上行侧，基于 FreeBSD 2.2.6。"),
    ("freebsd-stable", "2601639", "CL-RM-258208", "L4", "2.4.4-",
     "Brian McGovern 回顾去年 Usenix 后征集 OS QA 志愿者无人应募、仅少数想法与测试代码，遂放弃 QA 计划转做应用与拉新；"
     "并论发布冻结与测试期为零的窘境。"),
]


def main():
    vol = glob.glob(VOL_GLOB)[0]
    hosts = {}
    for d, _, fs in os.walk(vol):
        for f in fs:
            for _, _, _, _, pre, _ in BLOCKS:
                if f.startswith(pre) and f.endswith(".md"):
                    hosts[pre] = os.path.join(d, f)
    for lib in sorted({b[0] for b in BLOCKS}):
        narr, cmap, cand = [], {}, []
        for lb, pk, cid, lv, pre, nar in BLOCKS:
            if lb != lib:
                continue
            rel = os.path.relpath(hosts[pre], ROOT)
            narr.append((pk, rel, nar))
            cmap[pk] = {"claim_id": cid, "hosts": [rel], "lib": lib}
            cand.append((pk, lv))
        tag = lib.replace("-", "_")
        with io.open(f"script/008_8/narr_{tag}.tsv", "w", encoding="utf-8", newline="\n") as fh:
            for pk, host, nar in narr:
                fh.write(f"{pk}\t{host}\t{nar}\n")
        with io.open(f"script/008_8/claim_map_{tag}.json", "w", encoding="utf-8", newline="\n") as fh:
            json.dump(cmap, fh, ensure_ascii=False, indent=1)
        with io.open(f"script/008_8/candidates_{tag}.txt", "w", encoding="utf-8", newline="\n") as fh:
            for pk, lv in cand:
                fh.write(f"{pk}|{lv}\n")
        print(lib, len(narr), "->", tag)


if __name__ == "__main__":
    main()
