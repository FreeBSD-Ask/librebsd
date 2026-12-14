#!/usr/bin/env python3
"""008-4 T307 S4：向 V75.10.11.1 宿主写 DOC_MINE 块（has_block 幂等＋原子写），并置 YAML filled。"""
import os
import tempfile
from pathlib import Path

HOST = Path(r"D:\librebsd\05-卷册大纲\第75卷-BSD 史学：史料、方法与全球社区综合（1980–2026）"
            r"\第10章-BSD 世界化的综合论述\10.11-沉默与缺席的区别：史料判准的界定\10.11.1-沉默证据的判准界定.md")

ANCHOR = "DOC_MINE: ref11482#2"
BLOCK = """<!-- DOC_MINE: ref11482#2 -->
**学术记载**（证据等级：L2，来源：`historical_claims.duckdb.claim.CL-RM-499686`；t307-g4-b050 2026-12-09）

从沉默出发的论证须同时满足三项条件：事件若发生，被引为沉默的作者不可能一无所知；作者若知情，不可能不提及；作者若提及，今日应能见到证据。McGrew 指出任一项不成立时，沉默便不足以推出否定，并提醒结论之合理不应与其证据之力相混淆。引文出处：MCGREW T. The argument from silence. 2013.；引文按 L2 纪律：以上为背景性材料或学术二手，应与一手交叉验证，具体结论仍须回核原文与同期一手材料，不应单独引为定论。

"""


def main():
    text = HOST.read_text(encoding="utf-8")
    assert ANCHOR not in text, "块已存在（has_block 幂等）"
    assert text.count("status: skeleton") == 1
    out = text.replace("status: skeleton", "status: filled", 1)
    out = out.rstrip("\n") + "\n\n" + BLOCK.rstrip("\n") + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(HOST.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        os.replace(tmp, HOST)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print("written", HOST.name, "bytes", len(out.encode("utf-8")))


if __name__ == "__main__":
    main()
