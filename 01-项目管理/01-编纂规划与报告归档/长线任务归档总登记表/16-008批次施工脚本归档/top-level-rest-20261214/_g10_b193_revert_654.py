# -*- coding: utf-8 -*-
"""008-10 g10-b193（打回）：撤回 V14.6.5.4 的 DOC_MINE 块与两台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
SID = "V14.6.5.4"

hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + r"\**\6.5.4-*.md", recursive=True)
assert len(hits) == 1, hits
TREE = hits[0]

with open(TREE, encoding="utf-8", newline="") as f:
    src = f.read()
lines = src.split("\n")
start = next(i for i, ln in enumerate(lines) if ln.startswith("<!-- DOC_MINE: ref10912#url -->"))
# 块恒 5 行：锚、抬头、空、摘要、空（末空行可能并入文件尾）
assert lines[start + 1].startswith("**官方文档**"), lines[start + 1]
assert "CL-RM-497029" in lines[start + 1]
assert lines[start + 2] == ""
del lines[start:start + 4]
src = "\n".join(lines)
src = src.replace("status: filled", "status: skeleton", 1)
src = src.rstrip("\n") + "\n"
with open(TREE, "w", encoding="utf-8", newline="\n") as f:
    f.write(src)

with open(EXC, encoding="utf-8", newline="") as f:
    ex = f.read().split("\n")
hdr = ex[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hit = 0
for k, ln in enumerate(ex):
    if not ln:
        continue
    c = ln.split("\t")
    if c[ix["subsection_id"]] == SID:
        assert c[ix["status"]] == "supplemented", c[ix["status"]]
        c[ix["status"]] = "open"
        c[ix["resolution_kind"]] = "none"
        c[ix["resolution_ref"]] = ""
        c[ix["resolution_claim_id"]] = ""
        c[ix["registered_date"]] = "2026-11-06"
        ex[k] = "\t".join(c)
        hit += 1
assert hit == 1, hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(ex))

with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read().split("\n")
kept = [ln for ln in sup if not ln.startswith(SID + "\t")]
assert len(sup) - len(kept) == 1, (len(sup), len(kept))
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(kept))
print("reverted", TREE)
