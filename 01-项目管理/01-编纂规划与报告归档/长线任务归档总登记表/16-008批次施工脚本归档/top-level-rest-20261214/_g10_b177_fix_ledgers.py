# -*- coding: utf-8 -*-
"""008-10 g10-b177 修正：V73 例外台账两行回填＋supplement/V73.tsv 两行（树件已于前一步写入）。"""
ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V73.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V73.tsv"
DATE = "2026-12-12"
BATCH = "t307-g10-b177"
TASKS = {
    "V73.5.5.4": dict(ref="1575", cid="CL-RM-496544", stype="academic_work", tier="secondary_authoritative",
                      note="ref1575#30 McKusick《Twenty Years of Berkeley Unix》"),
    "V73.5.7.2": dict(ref="1575", cid="CL-RM-495502", stype="academic_work", tier="secondary_authoritative",
                      note="ref1575#30 McKusick《Twenty Years of Berkeley Unix》"),
}

with open(EXC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hdr = lines[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hit = {k: 0 for k in TASKS}
for k, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    sid = c[ix["subsection_id"]]
    if sid in TASKS:
        assert c[ix["status"]] == "open", (sid, c[ix["status"]])
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "doc_mine"
        c[ix["resolution_ref"]] = f"ref:{TASKS[sid]['ref']}"
        c[ix["resolution_claim_id"]] = TASKS[sid]["cid"]
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
        hit[sid] += 1
assert all(v == 1 for v in hit.values()), hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read()
if not sup.endswith("\n"):
    sup += "\n"
for sid, t in TASKS.items():
    sup += (f"{sid}\tcorpus_gap\t{t['ref']}\t{t['cid']}\t{t['stype']}\t{t['tier']}\tD1\t{BATCH}\tsupplemented\t"
            f"{t['note']}\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
