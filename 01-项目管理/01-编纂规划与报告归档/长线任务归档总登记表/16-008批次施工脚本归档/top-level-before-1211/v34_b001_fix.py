"""V34 首批候选表清理：修复 U+FFFD、补齐 batch 列。"""

import re
from pathlib import Path

p = Path(r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V34-ch1.tsv")
lines = p.read_text(encoding="utf-8").splitlines()
out = []
for i, line in enumerate(lines):
    line = re.sub(r"血统\ufffd+标准", "血统到标准", line)
    f = line.split("\t")
    if i > 0 and len(f) >= 13 and f[12] == "":
        f[12] = "g11-dg1-b001"
        line = "\t".join(f)
    out.append(line)
text = "\n".join(out) + "\n"
p.write_text(text, encoding="utf-8", newline="\n")
print("remaining FFFD:", text.count("\ufffd"), "rows:", len(out) - 1)
