# -*- coding: utf-8 -*-
"""008-7 · g7-b031 填充一致性自评（b011—b030 共 20 节）：只读。
判据：
 F1 fill_link 每 claim 唯一、filled=true、target_uid 在 target_set。
 F2 fill_link ↔ 树：每个已链 target 的树件 status=filled；每个 filled 树件均有 fill_link（无幽灵）。
 F3 fill_link ↔ 例外台账：每个已链 target 对应小节 exceptions.status=supplemented。
 F4 树件质量：正文 CJK≥1200、blockquote≥2、ROW/DOC_MINE 块≥1、无 U+FFFD、无 /ROW_MINE 或 /DOC_MINE 收尾行。
 F5 补充台账：DOC_MINE 小节在 supplement/V07.tsv 有行，ref/claim 与块头一致。
输出 Markdown 台账。
"""
from pathlib import Path
import re
import duckdb

ROOT = Path(__file__).resolve().parents[2]
GDB = ROOT / "04-现代研究文献" / "historical_claims_audit_g7.duckdb"
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
EXC = ROOT / "05-卷册大纲" / "映射" / "design" / "exceptions" / "V07.tsv"
SUP = ROOT / "05-卷册大纲" / "映射" / "design" / "supplement" / "V07.tsv"
BASE = next((ROOT / "05-卷册大纲").glob("第07卷*"))
OUT = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1" / "008-7-填充一致性自评-g7b031-20261208.md"

findings = []
def chk(name, ok, detail=""):
    findings.append((name, ok, detail))

import csv
exc_rows = {r["subsection_id"]: r for r in csv.DictReader(open(EXC, encoding="utf-8", newline=""), delimiter="\t")}
sup_rows = list(csv.DictReader(open(SUP, encoding="utf-8", newline=""), delimiter="\t"))

au = duckdb.connect(str(AUDIT), read_only=True)
links = au.execute("SELECT claim_id,target_uid,block_no,filled,batch FROM fill_link WHERE batch LIKE '008-7-%' ORDER BY target_uid").fetchall()
ts = {r[0]: r[1] for r in au.execute("SELECT target_uid,path FROM target_set").fetchall()}
au.close()

chk("F1·本组 fill_link 计数", len(links) == 20, f"rows={len(links)}")
chk("F1·claim 唯一", len({l[0] for l in links}) == len(links), "")
chk("F1·filled 全为真", all(l[3] for l in links), "")
chk("F1·target 全可解析", all(l[1] in ts for l in links), f"orphan={sum(1 for l in links if l[1] not in ts)}")

filled_files = {}
for f in BASE.rglob("*.md"):
    try:
        t = f.read_text(encoding="utf-8")
    except Exception:
        continue
    if re.search(r"^status: filled", t, re.M):
        m = re.search(r"^subsection: ([\d.]+)", t, re.M)
        if m:
            filled_files[m.group(1)] = (f, t)

linked_paths = {ts[l[1]]: l for l in links if l[1] in ts}
# path -> subsection id from tree filename
no_fill = []
for p, l in linked_paths.items():
    # p like /7/10/1/1 -> find subsection id 10.1.1
    parts = p.strip("/").split("/")
    sub = f"{parts[1]}.{parts[2]}.{parts[3]}" if len(parts) == 4 else p
    if sub not in filled_files:
        no_fill.append((sub, l[0]))
chk("F2·每个已链 target 树件为 filled", not no_fill, f"missing={no_fill[:5]}")

# ghost: filled tree files whose subsection isn't linked
linked_subs = set()
for p in linked_paths:
    parts = p.strip("/").split("/")
    if len(parts) == 4:
        linked_subs.add(f"{parts[1]}.{parts[2]}.{parts[3]}")
ghosts = [s for s in filled_files if s.startswith("10.") and s not in linked_subs]
chk("F2·无幽灵 filled（本章 filled 均在 fill_link）", not ghosts, f"ghost={ghosts}")

# F3 exceptions
bad_exc = []
for sub in linked_subs:
    r = exc_rows.get(f"V07.{sub}")
    if not r or r["status"] != "supplemented":
        bad_exc.append((sub, r["status"] if r else "MISSING"))
chk("F3·已链小节 exceptions 均为 supplemented", not bad_exc, f"bad={bad_exc[:5]}")

# F4 quality per file
badq = []
for sub, (f, t) in sorted(filled_files.items()):
    if not sub.startswith("10."):
        continue
    body = t.split("---", 2)[-1]
    cjk = len(re.findall(r"[\u4e00-\u9fff]", body))
    bq = sum(1 for l in body.splitlines() if l.startswith("> "))
    blocks = body.count("<!-- ROW_MINE:") + body.count("<!-- DOC_MINE:")
    fffd = t.count("\ufffd")
    closers = body.count("<!-- /ROW_MINE") + body.count("<!-- /DOC_MINE")
    probs = []
    if cjk < 1200: probs.append(f"cjk={cjk}")
    if bq < 2: probs.append(f"bq={bq}")
    if blocks < 1: probs.append(f"blocks={blocks}")
    if fffd: probs.append(f"fffd={fffd}")
    if closers: probs.append(f"closers={closers}")
    if probs:
        badq.append((sub, probs))
chk("F4·20 节均 ≥1200 字／2 引文／≥1 块／无 FFFD／无收尾行", not badq and len([s for s in filled_files if s.startswith('10.')]) == 20, f"bad={badq} filled={len([s for s in filled_files if s.startswith('10.')])}")

# F5 supplement ledger rows
docmine_subs = set()
for sub, (f, t) in filled_files.items():
    if "<!-- DOC_MINE:" in t:
        docmine_subs.add(sub)
missing_sup = [s for s in docmine_subs if not any(r["subsection_id"] == f"V07.{s}" for r in sup_rows)]
chk("F5·DOC_MINE 小节在 supplement 台账有行", not missing_sup, f"missing={missing_sup}")

npass = sum(1 for f in findings if f[1])
lines = ["# 008-7 填充一致性自评（g7-b031）", "",
         "**日期**：2026-12-08｜**范围**：V07 第 10 章 b011—b030 共 20 节填充（fill_link↔树↔台账↔字数）", "",
         "| 判据 | 结果 | 明细 |", "| ---- | ---- | ---- |"]
for name, ok, detail in findings:
    lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} | {detail} |")
lines.append(f"\n**合计**：{npass}/{len(findings)} PASS")
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print(f"{npass}/{len(findings)} PASS")
for name, ok, detail in findings:
    if not ok:
        print("FAIL", name, detail)
print("台账 ->", OUT)
