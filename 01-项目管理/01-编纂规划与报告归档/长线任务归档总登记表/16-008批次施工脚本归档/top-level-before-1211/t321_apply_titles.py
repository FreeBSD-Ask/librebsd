# -*- coding: utf-8 -*-
"""008-3 T321：把七卷 title-design 台账新题同步进 outline.txt。
仅替换小节行题名段（保留缩进、编号与 @@ 后注文）；dry-run 默认，--apply 写盘。"""
import io, re, sys

CN = {"零":0,"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
def cn2int(s):
    if s == "十": return 10
    if "十" in s:
        a, b = s.split("十", 1)
        return (CN[a] if a else 1) * 10 + (CN[b] if b else 0)
    return CN.get(s, 0)

MY = {"8":"V08","10":"V10","16":"V16","21":"V21","22":"V22","56":"V56","64":"V64"}
ledger = {}
for vol, pre in MY.items():
    for l in io.open("05-卷册大纲/映射/title-design/%s.tsv" % pre, encoding="utf-8"):
        f = l.rstrip("\n").split("\t")
        if f and f[0].startswith(pre + "."):
            ledger[f[0]] = f[4]

path = "05-卷册大纲/目录/data/outline.txt"
raw = io.open(path, encoding="utf-8", newline="").read()
lines = raw.split("\n")
vol_re = re.compile(r"^#\s+第([一二三四五六七八九十]+)卷")
sub_re = re.compile(r"^(\s{2}- (\d+)\.(\d+)\.(\d+) )(.+?)(@@.*|)$")
cur = None; changed = 0; same = 0; unmatched = 0
out = []
for ln in lines:
    m = vol_re.match(ln)
    if m:
        cur = str(cn2int(m.group(1))); out.append(ln); continue
    if ln.startswith("# "):
        cur = None; out.append(ln); continue
    if cur in MY:
        s = sub_re.match(ln)
        if s:
            sid = "%s.%s.%s.%s" % (MY[cur], s.group(2), s.group(3), s.group(4))
            nt = ledger.get(sid)
            if nt and nt != s.group(5):
                ln = s.group(1) + nt + (s.group(6) or "")
                changed += 1
            elif nt:
                same += 1
            else:
                unmatched += 1
    out.append(ln)

print("changed=%d same=%d unmatched=%d" % (changed, same, unmatched))
if "--apply" in sys.argv:
    io.open(path, "w", encoding="utf-8", newline="").write("\n".join(out))
    print("APPLIED")
else:
    print("DRY-RUN（--apply 写盘）")
