"""V34 首批：补齐 batch 列并按 C8e 预算换 2 题带外候选。"""

from pathlib import Path

p = Path(r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V34-ch1.tsv")
lines = p.read_text(encoding="utf-8").splitlines()
out = [lines[0]]
for line in lines[1:]:
    f = line.split("\t")
    while len(f) < 13:
        f.append("g11-dg1-b001")
    out.append("\t".join(f))

# (sid, 原选中号, 新选中号)
FIX = [("V34.1.1.1", 5, 1), ("V34.1.2.2", 1, 4)]
for sid, old_no, new_no in FIX:
    for i, line in enumerate(out[1:], 1):
        f = line.split("\t")
        if f[1] != sid:
            continue
        if f[2] == str(old_no):
            f[10] = "0"
            f[11] += "（C8e 预算让位）"
            out[i] = "\t".join(f)
        elif f[2] == str(new_no):
            f[10] = "1"
            f[11] = "C8e 预算：带外长题"
            out[i] = "\t".join(f)
text = "\n".join(out) + "\n"
p.write_text(text, encoding="utf-8", newline="\n")
print("rows", len(out) - 1)
