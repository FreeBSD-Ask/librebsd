# -*- coding: utf-8 -*-
"""清洗 2016Q3 状态报告 HTML → 纯文本，校验关键句逐字，产出预览。"""
import re

h = open("script/_008_g5/status_2016q3.html", encoding="utf-8", errors="replace").read()
# 去 script/style/nav 等
h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h)
h = re.sub(r"(?is)<br\s*/?>", "\n", h)
h = re.sub(r"(?is)</(p|div|h[1-6]|li|tr)>", "\n", h)
h = re.sub(r"(?is)<[^>]+>", " ", h)
# 实体
h = h.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&#39;", "'").replace("&quot;", '"')
h = re.sub(r"[ \t]+", " ", h)
h = re.sub(r"\n\s*\n+", "\n\n", h)
h = h.strip()

keys = [
    "we accepted for the first time well-known members of the community that are not src committers to co-mentor",
    "have officially accepted the use of external repositories, in particular github, as requested by students",
    "12 of 15 projects were successful",
]
for k in keys:
    print(("OK  " if k in h else "MISS"), k[:70])

open("script/_008_g5/status_2016q3_clean.txt", "w", encoding="utf-8", newline="\n").write(h)
print("len:", len(h))
i = h.find("Google Summer of Code 2016")
print(h[max(0, i-200):i+1200])