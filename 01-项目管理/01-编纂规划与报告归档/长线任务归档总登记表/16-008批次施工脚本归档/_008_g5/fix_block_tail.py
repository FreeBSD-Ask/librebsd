# -*- coding: utf-8 -*-
"""修复 DOC_MINE 块尾空行：确保两个小节文件以 '\n\n' 结尾（块形行 5 = 空行）。"""
import io

FILES = [
    "05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第5章-FreeBSD 的 GSoC 参与史（2005–2026）/5.4-学生向 committer 的转化与维护者队伍的补充/5.4.3-转化率的自述与限度.md",
    "05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第5章-FreeBSD 的 GSoC 参与史（2005–2026）/5.4-学生向 committer 的转化与维护者队伍的补充/5.4.4-转化人数的量值待核.md",
]
for p in FILES:
    raw = io.open(p, encoding="utf-8").read()
    if not raw.endswith("\n\n"):
        fixed = raw.rstrip("\n") + "\n\n"
        io.open(p, "w", encoding="utf-8", newline="\n").write(fixed)
        print("fixed:", p.split("/")[-1], "endswith -> \\n\\n")
    else:
        print("ok:", p.split("/")[-1])