# -*- coding: utf-8 -*-
"""盘点 V68 全部子节 status + section_note 证据指针，建 T318 填充队列。
只读。输出：skeleton/filled 计数、每个 skeleton 的 mat/refs 指针数、已补 exceptions 集合。"""
import os, re, glob

VOL = "68"
VOLDIR = "05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）"
exceptions = "05-卷册大纲/映射/design/exceptions/V68.tsv"
supplement = "05-卷册大纲/映射/design/supplement/V68.tsv"

# 已补节
done = set()
for line in open(supplement, encoding="utf-8").read().splitlines():
    p = line.split("\t")
    if p and p[0].startswith("V68."):
        done.add(p[0])
print("=== supplement 已补:", len(done), sorted(done))

def fm(text):
    if not text.startswith("---"):
        return {}, ""
    end = text.find("\n---", 3)
    head = text[3:end] if end > 0 else text[3:]
    body = text[end+4:] if end > 0 else ""
    d = {}
    key = None
    for ln in head.splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", ln)
        if m:
            key = m.group(1); d[key] = m.group(2).strip()
        elif key and ln.strip().startswith("-"):
            d[key] += " " + ln.strip()
    return d, body

rows = []
for path in glob.glob(VOLDIR + "/**/*.md", recursive=True):
    text = open(path, encoding="utf-8").read()
    d, body = fm(text)
    rel = os.path.relpath(path, VOLDIR)
    parts = rel.split(os.sep)
    # V68.<ch>.<sec>.<subsec> from frontmatter if present else path
    sub = d.get("subsection", "")
    st = d.get("status", "?")
    note = d.get("section_note", "")
    refs = re.findall(r"ref[:：]?\s*(\d+)", note)
    mats = re.findall(r"mat[:：]?\s*(\d+)", note)
    rows.append((sub or "?", st, rel, len(refs), len(mats), "ref" if refs else ("mat" if mats else "NONE")))

from collections import Counter
c = Counter(r[1] for r in rows)
print("=== status 分布:", dict(c))
print("\n=== skeleton 队列（含证据指针，按 refs 数降序）:")
skel = [r for r in rows if r[1] == "skeleton"]
skel.sort(key=lambda r: (-r[3], -r[4], r[0]))
for sub, st, rel, nr, nm, kind in skel:
    mark = "DONE" if sub in done else "    "
    print(f"{mark} {sub:14s} refs={nr} mat={nm} [{kind}]  {rel}")
print(f"\n=== 总计 skeleton={len(skel)} 已补={len([r for r in skel if r[0] in done])} 待填={len([r for r in skel if r[0] not in done])}")
