"""订正 V05-ch1.tsv 中 1.2-1.3 批的 batch 标签：g11-b011 -> g11-b012（第 27 行起）。"""

from pathlib import Path

p = Path(r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V05-ch1.tsv")
lines = p.read_text(encoding="utf-8").splitlines()
n = 0
for i in range(26, len(lines)):
    parts = lines[i].split("\t")
    if parts[-1] == "g11-b011":
        parts[-1] = "g11-b012"
        lines[i] = "\t".join(parts)
        n += 1
p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("fixed", n, "rows; total", len(lines))
