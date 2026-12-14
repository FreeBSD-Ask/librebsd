# -*- coding: utf-8 -*-
"""清洗 Stokely 博客 markdown 为纯文本，校验关键句逐字存在，产出预览文件。"""
import json
import re

d = json.load(open("script/_008_g5/stokely_blog2.json", encoding="utf-8"))
raw = d["results"][0]["raw_content"]

# markdown 链接 → 文字；图片 → 空
txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", raw)
txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", txt)
txt = re.sub(r"\n{3,}", "\n\n", txt)

keys = [
    "it got me wondering about the 58 students that participated in FreeBSD Projects for Summer of Code in 2005, 2006, and 2007",
    "the following 8 students (I hope I didn't forget any?) were given full commit access to the FreeBSD source code repository",
    "That brings the count to at least 9 former Summer of Code students that are now committers",
]
for k in keys:
    print(("OK  " if k in txt else "MISS"), k[:60])

open("script/_008_g5/stokely_blog_clean.txt", "w", encoding="utf-8", newline="\n").write(txt)
print("clean len:", len(txt))
print("---- head ----")
print(txt[:1200])
