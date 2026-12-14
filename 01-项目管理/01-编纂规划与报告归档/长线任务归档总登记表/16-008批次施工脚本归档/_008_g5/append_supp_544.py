# -*- coding: utf-8 -*-
"""S5 台账：向 supplement/V68.tsv 追加 V68.5.4.4 补证行（幂等）。"""
import io

P = "05-卷册大纲/映射/design/supplement/V68.tsv"
ROW = ("V68.5.4.4\tcorpus_gap\t11555\tCL-RM-499999\tweb_archive\tprimary\tD1\t"
       "supp-V68-b092-20261211\tsupplemented\t"
       "三年窗口 58 名学生分母（2005—2007）＋8 人名单＋3-17 评论“至少 9 人”（+Roman Divacky）；9/58≈15.5% 可算；"
       "2019 年“至少 33 人”无名单无方法不可复现；两数口径/来源/时点三异不可相减")

raw = io.open(P, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
assert not any(ln.startswith("V68.5.4.4\t") for ln in lines), "5.4.4 行已存在，停止"
lines.append(ROW)
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("appended; total lines =", len(lines))