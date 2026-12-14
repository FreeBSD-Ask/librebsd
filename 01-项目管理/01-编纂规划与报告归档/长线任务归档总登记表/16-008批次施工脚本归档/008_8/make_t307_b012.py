"""T307 补块批 12 输入构建（V06，跨三个邮件库，2026-12-08）。

每库一套 narr／claim_map／candidates（outline_writer 单次只认一个 --lib）。
"""

import glob
import io
import json
import os

ROOT = "05-卷册大纲"
VOL_GLOB = os.path.join(ROOT, "第06卷-*")

BLOCKS = [
    # lib, pk, claim_id, level, host 前缀, 叙述
    ("tech-kern", "210812", "CL-RM-236048", "L4", "2.4.5-",
     "John Kohl 回应 10 年后有人引用其论文：该文为 1993 年冬季 USENIX（圣地亚哥）《用日志结构化文件系统做三级存储管理》，"
     "亦其硕士论文与伯克利技术报告；他自评后续无人接续、未深入政策问题。"),
    ("freebsd-advocacy", "828185", "CL-RM-196378", "L4", "2.4.4-",
     "2006 年 5 月 USENIX 期间，John Baldwin 与 Michael Lucas 在 BoF 告示板认领周四晚 8:30 的 Salon C/D 场地办 "
     "FreeBSD BoF，Brian Reichert 回应欢呼将赴会。"),
    ("freebsd-fs", "1213379", "CL-RM-322168", "L3", "2.4.1-",
     "Erez Zadok 提醒 USENIX 的 FreeNIX 2002 专题投稿截止 2001 年 11 月 12 日：可交完整论文或 2—5 页扩展摘要，"
     "并给出征稿网址，称投稿可为 FreeBSD 一类项目带来曝光与反馈。"),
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
