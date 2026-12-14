# -*- coding: utf-8 -*-
import os, re, collections

d = "05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）"
stat_pat = re.compile(r"^status\s*[:：]\s*(\S+)", re.M)
# walk chapters
chap_status = collections.defaultdict(collections.Counter)
for root, dirs, files in os.walk(d):
    rel = os.path.relpath(root, d)
    parts = rel.split(os.sep)
    # find chapter dir
    ch = None
    for p in parts:
        if re.match(r"第\d+章", p):
            ch = p
            break
    if ch is None:
        ch = "(卷根)"
    for f in files:
        if not f.endswith(".md") or f == "index.md":
            continue
        txt = open(os.path.join(root, f), encoding="utf-8").read()
        m = stat_pat.search(txt)
        st = m.group(1) if m else "NO_STATUS"
        chap_status[ch][st] += 1
for ch in sorted(chap_status):
    c = chap_status[ch]
    print(f"{ch}: {dict(c)}")
