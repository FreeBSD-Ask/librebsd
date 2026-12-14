#!/usr/bin/env python3
"""V73.2.5.5 B3 订正：承认建构的书写底线 → 建构自认的伦理要求（tsv＋树件＋H1＋title.ok＋样本）。"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
OUTLINE = ROOT / "05-卷册大纲"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
OLD = "承认建构的书写底线"
NEW = "建构自认的伦理要求"

tsv = TD / "V73.tsv"
lines = tsv.read_text(encoding="utf-8").split("\n")
hdr = lines[0].split("\t")
ti, si, sti = hdr.index("title"), hdr.index("subsection_id"), hdr.index("status")
rows = []
hit = 0
for ln in lines[1:]:
    if not ln.strip():
        continue
    f = ln.split("\t")
    if f[si] == "V73.2.5.5":
        assert f[ti] == OLD, f[ti]
        f[ti] = NEW
        hit += 1
    rows.append(f)
assert hit == 1
out = "\t".join(hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"
tsv.write_text(out, encoding="utf-8", newline="\n")

# 树件
vd = list(OUTLINE.glob("第73卷*"))[0]
chd = list(vd.glob("第2章*"))[0]
sed = list(chd.glob("2.5-*"))[0]
p = sed / f"2.5.5-{OLD}.md"
txt = p.read_text(encoding="utf-8")
assert f"# 2.5.5 {OLD}" in txt
p.write_text(txt.replace(f"# 2.5.5 {OLD}", f"# 2.5.5 {NEW}", 1), encoding="utf-8", newline="\n")
np = sed / f"2.5.5-{NEW}.md"
assert not np.exists()
p.rename(np)

# title.ok
sha = hashlib.sha256(out.encode("utf-8")).hexdigest()
okp = TD / "approved" / "V73.title.ok"
ok = okp.read_text(encoding="utf-8")
ok = ok.replace(ok.split("ledger_sha256=")[1].split("\n")[0], sha)
ok = ok.replace("approved_at=2026-12-07", "approved_at=2026-12-07")
if "note=" in ok:
    ok = ok.replace("note=", "note=B3 订正 1 题（V73.2.5.5 书写底线→伦理要求）；", 1)
else:
    ok = ok.rstrip("\n") + "\nnote=B3 订正 1 题（V73.2.5.5 书写底线→伦理要求）\n"
okp.write_text(ok, encoding="utf-8", newline="\n")

# 样本
sp = WAVE / "008-10-V73第2章五候选全章.md"
st = sp.read_text(encoding="utf-8")
st = st.replace(f"{OLD}", f"{NEW}", 1)
sp.write_text(st, encoding="utf-8", newline="\n")
print("done", sha[:12])
