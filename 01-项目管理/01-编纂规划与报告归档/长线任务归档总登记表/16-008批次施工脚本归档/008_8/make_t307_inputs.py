"""T307 补块批输入构建（V06，2026-12-08 批 4）。

按文件前缀在卷树内解析宿主绝对路径，保证与磁盘字节一致（避免手抄全角冒号/连接号出错）。
输出 narr TSV／claim_map JSON／candidates TXT 至 script/008_8/。
"""

import glob
import io
import json
import os

ROOT = "05-卷册大纲"
VOL_GLOB = os.path.join(ROOT, "第06卷-*")

BLOCKS = [
    # pk, claim_id, host 前缀, 叙述（批 t307-g8-b011）
    ("16082", "CL-RM-027718", "2.4.2-",
     "Steve Miller 介绍 1989 年 1 月 Usenix 会议录 Dan Klein（SEI）的 RISC 对 CISC 论文：C 编译器使用 CISC "
     "花式指令不足 1%，常用的都是更基本的指令；花式指令难实现、简单指令更快，RISC 总体更快（作者本欲证反面）。"),
    ("7712", "CL-RM-019938", "1.1.3-",
     "Dick Dunn 就 USENIX 会员问卷中的“include 文件专利”发问：该申请悬置 15 年后刚获准，"
     "他希望知道专利内容与权利人，反对凭传闻，愿代为汇总邮件答复。"),
]
LEVELS = {"16082": "L4", "7712": "L3"}


def main():
    vol = glob.glob(VOL_GLOB)[0]
    hosts = {}
    for d, _, fs in os.walk(vol):
        for f in fs:
            for _, _, pre, _ in BLOCKS:
                if f.startswith(pre) and f.endswith(".md"):
                    hosts[pre] = os.path.join(d, f)
    narr = []
    cmap = {}
    cand = []
    for pk, cid, pre, nar in BLOCKS:
        host = hosts[pre]
        rel = os.path.relpath(host, ROOT)
        narr.append((pk, rel, nar))
        cmap[pk] = {"claim_id": cid, "hosts": [rel], "lib": "usenet_mail"}
        cand.append((pk, LEVELS[pk]))
    with io.open("script/008_8/narr_t307.tsv", "w", encoding="utf-8", newline="\n") as fh:
        for pk, host, nar in narr:
            fh.write(f"{pk}\t{host}\t{nar}\n")
    with io.open("script/008_8/claim_map_t307.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(cmap, fh, ensure_ascii=False, indent=1)
    with io.open("script/008_8/candidates_t307.txt", "w", encoding="utf-8", newline="\n") as fh:
        for pk, lv in cand:
            fh.write(f"{pk}|{lv}\n")
    for pk, host, _ in narr:
        print(pk, "->", os.path.basename(host))


if __name__ == "__main__":
    main()
