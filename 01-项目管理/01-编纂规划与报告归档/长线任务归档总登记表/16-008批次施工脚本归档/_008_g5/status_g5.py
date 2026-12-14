# -*- coding: utf-8 -*-
import os, re, collections

vols = {
    "V01": "第01卷-自由与必然：从图灵机到 UNIX（1830s–1989）",
    "V04": "第04卷-UNIX 人物志：创造者、维护者与记录者（1962–1990）",
    "V13": "第13卷-从 4.1BSD 到 4.3BSD 的 CSRG 时代（1981–1986）",
    "V25": "第25卷-4.4BSD-Lite2 与伯克利谢幕（1994–2005）",
    "V35": "第35卷-Linux 时代 BSD 与 UNIX 技术的归名（1991–2026）",
    "V50": "第50卷-DragonFly BSD 人物志：小社区的成员与记录（2003–2026）",
    "V65": "第65卷-BSD 治理制度比较（1993–2026）",
    "V68": "第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）",
}
base = "05-卷册大纲"
stat_pat = re.compile(r"^status\s*[:：]\s*(\S+)", re.M)
tot = collections.Counter()
for v, d in vols.items():
    c = collections.Counter()
    nch = 0
    for root, dirs, files in os.walk(os.path.join(base, d)):
        for f in files:
            if f == "index.md" or f.endswith(".md") is False:
                continue
            p = os.path.join(root, f)
            try:
                txt = open(p, encoding="utf-8").read()
            except Exception:
                continue
            m = stat_pat.search(txt)
            st = m.group(1) if m else "NO_STATUS"
            c[st] += 1
            tot[st] += 1
        if any(f == "index.md" for f in files) or files:
            pass
    print(v, dict(c), "sum=", sum(c.values()))
print("TOTAL", dict(tot))
