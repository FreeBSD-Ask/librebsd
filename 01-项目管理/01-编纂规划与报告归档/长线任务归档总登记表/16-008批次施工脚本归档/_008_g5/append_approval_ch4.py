"""补记 V01 第 4 章 approvals 行（他线重写 approvals 后丢失，按现行 sha 补记）。"""

import io

P = r"D:\librebsd\05-卷册大纲\映射\title-design\approvals.tsv"
sha = "eb4c20fc9fdc64fffda5b8601707a01930df14d7e7faaf07994d4da1515f4726"
line = ("title\tV01\t370\t%s\tykla\t2026-12-07\t"
        "008-5 T311 第4章 36 题落账（五候选 batch R8b0085V01C4；status=final；"
        "status_pre008 存原 final；supersedes c9965e9475d8）\n" % sha)
txt = io.open(P, encoding="utf-8").read()
if sha in txt and "第4章 36 题落账" in txt:
    print("already present")
else:
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(P, "w", encoding="utf-8", newline="\n").write(txt + line)
    print("appended", len(line))