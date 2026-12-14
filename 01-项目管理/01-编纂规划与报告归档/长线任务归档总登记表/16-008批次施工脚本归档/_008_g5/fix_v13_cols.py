"""V13 台账列修复：为 10 列数据行补 status_pre008=final（原 status 全为 final）。"""

import io

P = r"05-卷册大纲/映射/title-design/V13.tsv"
lines = io.open(P, encoding="utf-8").read().split("\n")
hdr = lines[0].split("\t")
assert len(hdr) == 11 and hdr[-1] == "status_pre008", hdr
out = [lines[0]]
for ln in lines[1:]:
    if not ln.strip():
        continue
    c = ln.split("\t")
    if len(c) == 10:
        assert c[9] == "final"
        c = c + ["final"]
    assert len(c) == 11, c[:2]
    out.append("\t".join(c))
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("rows", len(out) - 1, "all 11 cols")
