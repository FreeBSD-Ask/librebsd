"""008-11 C8e 终订正：V05.1.6.5 换同分带外候选。"""

from pathlib import Path

TD = Path(r"D:\librebsd\05-卷册大纲\映射\title-design")
cand = TD / "title_candidate/V05-ch1.tsv"
tsv = TD / "V05.tsv"

sid, old_no, new_no = "V05.1.6.5", 3, 1
why = "C8e 预算：同分带外长题"

lines = cand.read_text(encoding="utf-8").splitlines()
new_title = None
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
        new_title = f[3]
        lines[i] = "\t".join(f)
assert new_title, "new candidate not found"
cand.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

rows = tsv.read_text(encoding="utf-8").splitlines()
n = 0
for i, line in enumerate(rows[1:], 1):
    f = line.split("\t")
    if f[0] == sid:
        f[4] = new_title
        rows[i] = "\t".join(f)
        n += 1
assert n == 1, n
tsv.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
print("swapped", sid, "->", new_title)
