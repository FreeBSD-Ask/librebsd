# -*- coding: utf-8 -*-
"""008-6 U-08 · V12 块形不合规逐处分类（只读，不改盘）。"""
import re
import subprocess

D = "./00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool.exe"
OUT = subprocess.run([D, "audit-supplement-chain", "--check", "--vol", "V12"],
                     capture_output=True, text=True, encoding="utf-8").stdout

anchor_re = re.compile(r"^<!-- DOC_MINE: ref(\d+)#(\d+|url) -->$")
head_re = re.compile(
    r"^\*\*(?P<head>[^*]+)\*\*（证据等级：(?P<lv>L[1-5])，来源：`historical_claims\.duckdb\.claim\.(?P<cid>CL-RM-\d{6}|CL-\d{1,2}-\d{3,5})`；(?P<batch>[^）]+)）$"
)

lines = OUT.split("\n")
finds = []
for ln in lines:
    if "块形不合规" in ln:
        m = re.search(r"^\[FAIL\] D2 (.+?):(\d+) 块形不合规", ln)
        if m:
            finds.append((m.group(1), int(m.group(2))))

cache = {}
paren_bad = []       # 抬头含嵌套全角括号
eof_bad = []         # 锚在文件末 5 行内、无尾空行
other = []
for path, lineno in finds:
    if path not in cache:
        cache[path] = open("05-卷册大纲/" + path, encoding="utf-8", newline="").read().split("\n")
    fl = cache[path]
    n = len(fl)
    if lineno >= n or not anchor_re.match(fl[lineno - 1].strip()):
        other.append((path, lineno, "锚行失配"))
        continue
    head_line = fl[lineno] if lineno < n else ""
    if not head_re.match(head_line.strip()):
        # 抬头含 ）？
        if "）" in head_line and re.match(r"^\*\*[^*]+\*\*（证据等级：", head_line.strip()):
            paren_bad.append((path, lineno, head_line.strip()[:150]))
        else:
            other.append((path, lineno, head_line.strip()[:80]))
        continue
    # 抬头合规但块形不合规 → 末尾无尾空行
    seg = fl[lineno:lineno + 4]
    if len(seg) < 4 or seg[3].strip() != "":
        eof_bad.append((path, lineno, f"末行 idx={len(fl)}"))

print("发现总数", len(finds))
print("抬头嵌套括号", len(paren_bad))
print("末块无尾空行", len(eof_bad))
print("其他", len(other))
for o in other[:10]:
    print("  OTHER", o)

import collections
pat = collections.Counter()
for p, l, h in paren_bad:
    m = re.search(r"；([^）]*)）$", h)
    seg = h[h.index("；") + 1:]
    # 归类
    if "（" in seg:
        pat["含嵌套括号"] += 1
    else:
        pat["其他"] += 1
print("抬头段形态:", pat)
# 打印去重的抬头批次串（前 20 种）
seen = {}
for p, l, h in paren_bad:
    seg = h[h.index("；") + 1:]
    seen.setdefault(seg, []).append(p)
print("不同抬头段数:", len(seen))
for seg, ps in sorted(seen.items(), key=lambda kv: -len(kv[1]))[:25]:
    print(f"  {len(ps):>4}  {seg}")
# EOF 类样例
print("EOF 样例:")
for e in eof_bad[:5]:
    print("  ", e[0], e[1], e[2])