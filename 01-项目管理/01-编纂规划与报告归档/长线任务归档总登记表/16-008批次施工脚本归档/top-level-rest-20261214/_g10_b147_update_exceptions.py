# -*- coding: utf-8 -*-
"""008-10 g10-b147：V14 例外台账三行 open→supplemented 回填（ROW_MINE）。"""
import sys

PATH = r"D:\librebsd\05-卷册大纲\映射\design\exceptions\V14.tsv"
TARGETS = {
    "V14.3.4.1": "ROW_MINE:usenet_mail.messages.3869",
    "V14.6.1.2": "ROW_MINE:usenet_mail.messages.128983",
    "V14.6.1.4": "ROW_MINE:usenet_mail.messages.128983",
}
CLAIMS = {
    "V14.3.4.1": "CL-RM-017661",
    "V14.6.1.2": "CL-RM-011947",
    "V14.6.1.4": "CL-RM-011947",
}
DATE = "2026-12-11"

with open(PATH, encoding="utf-8", newline="") as f:
    raw = f.read()
lines = raw.split("\n")
header = lines[0].split("\t")
idx = {name: i for i, name in enumerate(header)}
hit = {k: 0 for k in TARGETS}
out = []
for ln in lines:
    if not ln:
        out.append(ln)
        continue
    cols = ln.split("\t")
    sid = cols[idx["subsection_id"]]
    if sid in TARGETS:
        hit[sid] += 1
        assert cols[idx["status"]] == "open", (sid, cols[idx["status"]])
        cols[idx["status"]] = "supplemented"
        cols[idx["resolution_kind"]] = "row_mine"
        cols[idx["resolution_ref"]] = TARGETS[sid]
        cols[idx["resolution_claim_id"]] = CLAIMS[sid]
        cols[idx["registered_date"]] = DATE
        out.append("\t".join(cols))
    else:
        out.append(ln)
assert all(v == 1 for v in hit.values()), hit
new = "\n".join(out)
assert new != raw
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(new)
print("updated:", hit)
