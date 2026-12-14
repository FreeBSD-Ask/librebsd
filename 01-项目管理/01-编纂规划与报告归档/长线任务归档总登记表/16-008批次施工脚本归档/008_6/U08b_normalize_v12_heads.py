# -*- coding: utf-8 -*-
"""008-6 U-08a · V12 块形归一（dry-run／--apply）。

归一动作（只触碰 DOC_MINE 抬头行的批次字段与文件尾空行，不动摘要、著录、等级、CID）：
1. 抬头批次串尾 `（X）` → `·X`（去嵌套全角括号，保留注记文字）。
2. 末块为 DOC_MINE 而文件无尾空行者，补一个换行（使 text.lines() 有第 4 行空位）。

用法：python -I U08b_normalize_v12_heads.py [--apply]
"""
import glob
import re
import sys

ROOT = "05-卷册大纲/第12卷-BSD 伊始与早期发行（1973–1981）"
APPLY = "--apply" in sys.argv

prefix = re.compile(r'^\*\*(?P<head>[^*]+)\*\*（证据等级：(?P<lv>L[1-5])，来源：`historical_claims\.duckdb\.claim\.(?P<cid>CL-RM-\d{6}|CL-\d{1,2}-\d{3,5})`；(?P<batch>.*)）$')
strict = re.compile(r'^\*\*[^*]+\*\*（证据等级：L[1-5]，来源：`historical_claims\.duckdb\.claim\.(CL-RM-\d{6}|CL-\d{1,2}-\d{3,5})`；[^）]+）$')
tail_paren = re.compile(r'^(?P<pre>.+?)（(?P<note>[^（）]*)）$')
anchor_re = re.compile(r'^<!-- DOC_MINE: ref(\d+)#(\d+|url) -->$')

changed_lines = []
trans = {}
files_to_fix = {}
eof_fix = []

files = sorted(glob.glob(ROOT + "/**/*.md", recursive=True))
for path in files:
    raw = open(path, encoding="utf-8", newline="").read()
    had_final_nl = raw.endswith("\n")
    lines = raw.split("\n")
    dirty = False
    for i, ln in enumerate(lines):
        m = prefix.match(ln.strip())
        if not m:
            continue
        batch = m.group("batch")
        if "（" not in batch:
            continue
        tm = tail_paren.match(batch)
        assert tm, ("批次串尾部括号形态异常", path, i + 1, batch)
        newbatch = tm.group("pre") + "·" + tm.group("note")
        newline = ln.replace("；" + batch + "）", "；" + newbatch + "）")
        assert ln.strip() != newline.strip()
        assert strict.match(newline.strip()), ("归一后仍不合规", path, i + 1, newline)
        assert "（" not in newbatch and "）" not in newbatch
        lines[i] = newline
        dirty = True
        trans[newbatch] = trans.get(newbatch, 0) + 1
        changed_lines.append((path, i + 1))
    text = "\n".join(lines)
    # 尾空行：末块为 DOC_MINE 且文件以 body\n 收尾
    if not text.endswith("\n\n") and text.endswith("\n"):
        body = [x for x in text.split("\n") if x.strip()]
        if body:
            last = body[-1]
            if not anchor_re.match(last.strip()) and last.strip() and not last.startswith("<!-- DOC_MINE"):
                # 判断最后一个块是否为 DOC_MINE：找最后一条锚行
                idx = [j for j, x in enumerate(text.split("\n")) if anchor_re.match(x.strip())]
                if idx and len(text.split("\n")) - idx[-1] <= 4:
                    text = text.rstrip("\n") + "\n\n"
                    eof_fix.append((path,))
                    dirty = True
    if dirty:
        files_to_fix[path] = text

print("抬头归一行数:", len(changed_lines), " 涉及文件:", len({p for p, _ in changed_lines}))
print("尾空行补齐文件:", len(eof_fix))
print("合计改写文件:", len(files_to_fix))
print("归一后不同批次串:", len(trans))
for k, v in sorted(trans.items(), key=lambda kv: -kv[1])[:10]:
    print(f"  {v:>3}  {k}")

if APPLY:
    for path, text in files_to_fix.items():
        open(path, "w", encoding="utf-8", newline="\n").write(text)
    print("已写盘:", len(files_to_fix), "件")
else:
    print("dry-run：未写盘")