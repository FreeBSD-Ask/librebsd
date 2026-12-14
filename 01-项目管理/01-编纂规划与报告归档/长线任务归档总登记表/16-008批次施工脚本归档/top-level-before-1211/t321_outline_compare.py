# -*- coding: utf-8 -*-
"""008-3 T321 只读审计：outline.txt 与七卷 title-design 台账逐小节比对。
输出：差异汇总（改题／缺行／多行）与逐条差异 TSV。不改任何文件。"""
import io, re, csv

CN = {"零":0,"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9}
def cn2int(s):
    if s == "十": return 10
    if "十" in s:
        a, b = s.split("十", 1)
        tens = CN[a] if a else 1
        ones = CN[b] if b else 0
        return tens * 10 + ones
    return CN.get(s, 0)

MY = {"8":"V08","10":"V10","16":"V16","21":"V21","22":"V22","56":"V56","64":"V64"}
# 台账新题
ledger = {}
for vol, pre in MY.items():
    tsv = "05-卷册大纲/映射/title-design/%s.tsv" % pre
    for l in io.open(tsv, encoding="utf-8"):
        f = l.rstrip("\n").split("\t")
        if f and f[0].startswith(pre + "."):
            ledger.setdefault(vol, {})[f[0]] = f[4]

out_rows = []
cur_vol = None
vol_re = re.compile(r"^#\s+第([一二三四五六七八九十]+)卷")
sub_re = re.compile(r"^\s{2}- (\d+)\.(\d+)\.(\d+) (.+?)(?:@@|$)")
for ln in io.open("05-卷册大纲/目录/data/outline.txt", encoding="utf-8"):
    m = vol_re.match(ln)
    if m:
        cur_vol = str(cn2int(m.group(1))); continue
    if ln.startswith("# "):
        cur_vol = None; continue
    if cur_vol in MY:
        s = sub_re.match(ln.rstrip("\n"))
        if s:
            sid = "%s.%s.%s.%s" % (MY[cur_vol], s.group(1), s.group(2), s.group(3))
            out_rows.append((cur_vol, sid, s.group(4).strip()))

seen = {}
for vol, sid, title in out_rows:
    seen.setdefault(vol, {})[sid] = title

print("卷\toutline行\t改题\t缺行(台账有outline无)\t多行(outline有台账无)")
diff_rows = []
for vol in sorted(MY, key=int):
    led = ledger.get(vol, {}); ol = seen.get(vol, {})
    changed = [(sid, ol[sid], led[sid]) for sid in ol if sid in led and ol[sid] != led[sid]]
    missing = [sid for sid in led if sid not in ol]
    extra = [sid for sid in ol if sid not in led]
    print("%s\t%d\t%d\t%d\t%d" % (vol, len(ol), len(changed), len(missing), len(extra)))
    for sid, ot, nt in changed:
        diff_rows.append([vol, sid, "CHANGE", ot, nt])
    for sid in missing:
        diff_rows.append([vol, sid, "MISSING_IN_OUTLINE", "", led[sid]])
    for sid in extra:
        diff_rows.append([vol, sid, "EXTRA_IN_OUTLINE", ol[sid], ""])

w = csv.writer(io.open("05-卷册大纲/映射/parallel/content/00-008-3-T321-outline比对-20261208.tsv", "w", encoding="utf-8", newline=""))
w.writerow(["vol", "subsection_id", "kind", "outline_title", "ledger_title"])
for r in diff_rows: w.writerow(r)
print("diff rows:", len(diff_rows))
