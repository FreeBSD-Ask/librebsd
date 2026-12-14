# -*- coding: utf-8 -*-
"""正确解析 V68 skeleton 的 section_note（block scalar）ref 编号，核对库内源就绪情况。
只读。输出：section_note 含 ref N 且 N 在 references 表的 skeleton（库内源就绪，可单库填充）。"""
import os, re, glob
import duckdb

VOLDIR = "05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）"
con = duckdb.connect("04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb", read_only=True)
lib_refs = set(r[0] for r in con.execute('SELECT id FROM "references"').fetchall())

done = set()
for line in open("05-卷册大纲/映射/design/supplement/V68.tsv", encoding="utf-8").read().splitlines():
    p = line.split("\t")
    if len(p) > 2 and p[0].startswith("V68."):
        done.add(p[0])

def fm(text):
    if not text.startswith("---"): return {}
    end = text.find("\n---", 3); head = text[3:end] if end > 0 else text[3:]
    d = {}; key = None; buf = []
    for ln in head.splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", ln)
        if m:
            if key: d[key] = "\n".join(buf).strip()
            key = m.group(1); buf = [m.group(2)]
        elif key is not None:
            buf.append(ln)
    if key: d[key] = "\n".join(buf).strip()
    return d

rows = []
for path in glob.glob(VOLDIR + "/**/*.md", recursive=True):
    text = open(path, encoding="utf-8").read()
    d = fm(text)
    sub = d.get("subsection", "?"); st = d.get("status", "?")
    if st != "skeleton": continue
    note = d.get("section_note", "").replace("\n", " ")
    refs = [int(x) for x in re.findall(r"ref\s*(\d{3,6})", note)]
    inlib = [r for r in refs if r in lib_refs]
    rows.append((sub, refs, inlib, sub in done))

rows.sort(key=lambda r: (-len(r[2]), r[0]))
print("=== 库内源就绪（section_note ref 命中 references 表）的 skeleton ===")
n_ready = 0
for sub, refs, inlib, ind in rows:
    if inlib:
        n_ready += 1
        mark = "DONE" if ind else "todo"
        print(f"[{mark}] {sub:12s} in-lib refs={inlib}  all-refs={refs}")
print(f"\n库内源就绪共 {n_ready}；其中待填 {len([r for r in rows if r[2] and not r[3]])}")
print(f"skeleton 总数 {len(rows)}；含任意 ref 指针 {len([r for r in rows if r[1]])}")
