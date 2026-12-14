"""008-11 C8e 预算订正：8 题换带外候选（不改批准指纹，仅落盘供门禁预验）。"""

from pathlib import Path

TD = Path(r"D:\librebsd\05-卷册大纲\映射\title-design")
cand = TD / "title_candidate/V05-ch1.tsv"
tsv = TD / "V05.tsv"

# (subsection_id, 原选中号, 新选中号, 理由)
FIX = [
    ("V05.1.1.1", 1, 3, "C8e 预算：带外长题，避免整卷 8-12 字超限"),
    ("V05.1.1.2", 1, 2, "C8e 预算：带外长题"),
    ("V05.1.1.3", 1, 2, "C8e 预算：带外长题（同分）"),
    ("V05.1.2.3", 2, 4, "C8e 预算：带外长题"),
    ("V05.1.3.4", 2, 5, "C8e 预算：带外长题"),
    ("V05.1.4.3", 2, 5, "C8e 预算：带外长题（同分）"),
    ("V05.1.4.4", 1, 4, "C8e 预算：带外长题（同分）"),
    ("V05.1.6.1", 1, 2, "C8e 预算：带外长题（同分）"),
]

lines = cand.read_text(encoding="utf-8").splitlines()
new_title = {}
for sid, old_no, new_no, why in FIX:
    for i, line in enumerate(lines[1:], 1):
        f = line.split("\t")
        if f[1] != sid:
            continue
        if f[2] == str(old_no):
            f[10] = "0"
            f[11] += "（C8e 预算让位）"
            lines[i] = "\t".join(f)
        elif f[2] == str(new_no):
            f[10] = "1"
            f[11] = why
            new_title[sid] = f[3]
            lines[i] = "\t".join(f)
cand.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

rows = tsv.read_text(encoding="utf-8").splitlines()
n = 0
for i, line in enumerate(rows[1:], 1):
    f = line.split("\t")
    if f[0] in new_title:
        f[4] = new_title[f[0]]
        rows[i] = "\t".join(f)
        n += 1
assert n == len(FIX), n
tsv.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
print("swapped", n)
