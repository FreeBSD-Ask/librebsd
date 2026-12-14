# -*- coding: utf-8 -*-
"""g11-dg1-b040 候选自检：尾簇、长度、的题、C8e 带宽（临时脚本，不入库）。"""
import csv
from collections import Counter

CAND = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V37-ch1.tsv"

SEL = [
    ("V37.6.5.1", "暂存安装根：宿主与目标的隔断"),
    ("V37.6.5.2", "TARGET 与 sysroot：两级目标描述"),
    ("V37.6.5.3", "统一前缀：交叉工具链的命名"),
    ("V37.6.5.4", "构建前后：暂存目录的清理顺序"),
    ("V37.6.5.5", "目标机与模拟器：跨架构的验收"),
    ("V37.6.6.1", "责任为界：基本系统与 Ports 树"),
    ("V37.6.6.2", "来源与版本：引入的登记规则"),
    ("V37.6.6.3", "许可条款：引入前的准入审查"),
    ("V37.6.6.4", "上游与本地：内嵌代码的双重维护"),
    ("V37.6.6.5", "本地修改与上游升级：耦合的代价"),
]


def tlen(t: str) -> int:
    return sum(1 for c in t if not c.isspace())


rows = [r for r in csv.reader(open(CAND, encoding="utf-8"), delimiter="\t") if len(r) >= 13]
rows = rows[1:]
latest = {}
for r in rows:
    if r[10] == "1":
        latest[r[1]] = r
sel = list(latest.values())
print("selected subsections:", len(sel))
tails = Counter(r[3][-2:] for r in sel)

new_tails = Counter()
new_de = new_band = 0
for sid, t in SEL:
    L = tlen(t)
    de = t.count("的")
    band = 8 <= L <= 12
    tail = t[-2:]
    new_tails[tail] += 1
    new_de += 1 if de else 0
    new_band += 1 if band else 0
    prior = tails.get(tail, 0)
    flag = " TAIL-OVER" if prior + new_tails[tail] > 3 else ""
    print(f"{sid} len={L:2d} de={de} band={band} tail={tail} prior={prior}{flag} | {t}")

n = len(sel) + len(SEL)
de_total = sum(1 for r in sel if "的" in r[3]) + new_de
band_total = sum(1 for r in sel if 8 <= tlen(r[3]) <= 12) + new_band
print(f"\ncumulative n={n} 的题={de_total} ({de_total/n:.1%}) 8-12={band_total} ({band_total/n:.1%})")

seen = {r[3]: r[1] for r in sel}
dup = [(t, seen[t], sid) for sid, t in SEL if t in seen]
print("dups:", dup if dup else "none")
