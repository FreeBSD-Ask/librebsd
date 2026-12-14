# -*- coding: utf-8 -*-
"""008-5 T318 整改 b118 收口：为 V68.9.1.1—9.1.5 在 supplement/V68.tsv 追加补证行（D1 需要）。
映射：ref11598→CL-RM-500176、ref11599→CL-RM-500177。
9.1.1/9.1.5 各两行（两源），9.1.2/9.1.3/9.1.4 各一行（ref11599）。共 8 行。
仅追加，不改既有行；幂等（已存在同 subsection+ref 则跳过）。
"""
import hashlib

P = "05-卷册大纲/映射/design/supplement/V68.tsv"
now_batch = "supp-V68-b118"
rows = [
    ("V68.9.1.1", "11598", "CL-RM-500176", "https://www.freebsd.org/releases/7.0R/relnotes/"),
    ("V68.9.1.1", "11599", "CL-RM-500177", "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"),
    ("V68.9.1.2", "11599", "CL-RM-500177", "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"),
    ("V68.9.1.3", "11599", "CL-RM-500177", "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"),
    ("V68.9.1.4", "11599", "CL-RM-500177", "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"),
    ("V68.9.1.5", "11598", "CL-RM-500176", "https://www.freebsd.org/releases/7.0R/relnotes/"),
    ("V68.9.1.5", "11599", "CL-RM-500177", "https://cgit.freebsd.org/src/plain/sys/contrib/openzfs/README.md"),
]

raw = open(P, "rb").read()
before_sha = hashlib.sha256(raw).hexdigest()
text = raw.decode("utf-8")
lines = text.split("\n")
# 既有 (subsection, ref) 集合
existing = set()
for l in lines[1:]:
    c = l.split("\t")
    if len(c) > 2:
        existing.add((c[0], c[2]))

added = []
for sub, rid, cid, note in rows:
    if (sub, rid) in existing:
        print("skip exists:", sub, rid); continue
    line = "\t".join([sub, "corpus_gap", rid, cid, "official_doc", "primary", "D2", now_batch, "supplemented",
                      "联网补证（%s）：%s" % (now_batch, note)])
    added.append(line)

# 追加在文件末尾（保持结尾换行）
base = text.rstrip("\n")
new = base + "\n" + ("\n".join(added) + "\n" if added else "")
data = new.encode("utf-8")
open(P, "wb").write(data)
print("added rows:", len(added))
print("before sha:", before_sha)
print("after  sha:", hashlib.sha256(open(P, "rb").read()).hexdigest())
print("lines before/after:", len(raw.split(b"\n")), len(data.split(b"\n")))