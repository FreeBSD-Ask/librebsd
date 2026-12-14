# -*- coding: utf-8 -*-
"""S5 台账：向 supplement/V68.tsv 追加 V68.5.5.5 补证行（幂等）。"""
import io

P = "05-卷册大纲/映射/design/supplement/V68.tsv"
ROW = ("V68.5.5.5\tcorpus_gap\t10165\tCL-RM-494001\tofficial_doc\tprimary\tD1\t"
       "supp-V68-b096-20261212\tsupplemented\t"
       "官方项目页只列 accepted（2019 七名／2016 十五名／2011 十七名）；未通过三层（申请未取／选中未完成／完成未落地）缺载程度不同；"
       "以录取数为分母的失败率只是局部；未通过面为“第五个缺位口径”（与 5.6 四口径并读）")

raw = io.open(P, encoding="utf-8").read()
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
assert not any(ln.startswith("V68.5.5.5\t") for ln in lines), "5.5.5 行已存在，停止"
lines.append(ROW)
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("appended; total lines =", len(lines))