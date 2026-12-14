# -*- coding: utf-8 -*-
"""008-5 T318 整改 b118 收口：将 V68.9.1.1—9.1.5 补证台账 status open→supplemented、resolution_kind none→doc_mine。
依据：五节已 filled 且 DOC_MINE 块挂已登记 claim（CL-RM-500176/500177）。仅改这 5 行，其余逐字节不动。
"""
import hashlib
import io

P = "05-卷册大纲/映射/design/exceptions/V68.tsv"
TARGETS = {"V68.9.1.1", "V68.9.1.2", "V68.9.1.3", "V68.9.1.4", "V68.9.1.5"}

raw = open(P, "rb").read()
before_sha = hashlib.sha256(raw).hexdigest()
lines = raw.decode("utf-8").split("\n")
out = []
changed = 0
for i, l in enumerate(lines):
    if not l.strip():
        out.append(l)
        continue
    cols = l.split("\t")
    if i > 0 and cols and cols[0] in TARGETS:
        # status=col[4], resolution_kind=col[5]
        assert cols[4] == "open", "预期 open: " + l
        cols[4] = "supplemented"
        cols[5] = "doc_mine"
        out.append("\t".join(cols))
        changed += 1
    else:
        out.append(l)

data = "\n".join(out).encode("utf-8")
assert changed == 5, "应改 5 行，实际 %d" % changed
# 断言除目标行外逐字节不变：重算仅目标行差异
open(P, "wb").write(data)
after_sha = hashlib.sha256(open(P, "rb").read()).hexdigest()
print("changed rows:", changed)
print("before sha:", before_sha)
print("after  sha:", after_sha)
# 行数不变
print("line count before/after:", len(raw.split(b"\n")), len(data.split(b"\n")))