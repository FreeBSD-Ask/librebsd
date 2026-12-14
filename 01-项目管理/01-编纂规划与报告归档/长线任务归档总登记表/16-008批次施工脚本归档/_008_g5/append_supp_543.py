# -*- coding: utf-8 -*-
"""S5 台账：向 supplement/V68.tsv 追加 V68.5.4.3 补证行（幂等）。"""
import io

P = "05-卷册大纲/映射/design/supplement/V68.tsv"
ROW = ("V68.5.4.3\tcorpus_gap\t10112\tCL-RM-499983\tofficial_doc\tprimary\tD1\t"
       "supp-V68-b091-20261211\tsupplemented\t"
       "率不可算：三种自述（“不少人”“至少 9”“至少 33”）；分子是下界无名单、分母三口径（名额/资助/归档）、"
       "年份不对应、自述有动机；OpenBSD“回报不足”为反向自述；率不可算≠转化不发生")

raw = io.open(P, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
assert not any(ln.startswith("V68.5.4.3\t") for ln in lines), "5.4.3 行已存在，停止"
lines.append(ROW)
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("appended; total lines =", len(lines))
