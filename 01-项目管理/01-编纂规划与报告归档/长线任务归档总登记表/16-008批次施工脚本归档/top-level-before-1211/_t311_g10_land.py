#!/usr/bin/env python3
"""T311 落账（008-10）：8 卷第 1 章 307 题 → title-design/V{NN}.tsv + 树件改名 + title.ok 重签。

dry-run 默认；--apply 写盘。
来源：wave1/008-10-V{NN}第1章五候选全章.md（拟选＝每行第一候选）；
      C8B_FIX 为本批 C8b 尾簇预检订正（7 题，改取行内另一候选，不新拟）。
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
OUTLINE = ROOT / "05-卷册大纲"
APPLY = "--apply" in sys.argv
TODAY = "2026-12-07"

VOLS = [14, 24, 26, 39, 42, 52, 61, 73]

# C8b 尾簇订正：sid -> (新拟选, 原拟选)  —— 取该行候选中另一条，尾词避开既有簇
C8B_FIX = {
    "V14.1.4.5": "两人分工与运作",
    "V42.1.1.2": "四人名单的记载",
    "V42.1.5.1": "构成面的可见记录",
    "V61.1.4.1": "同源决定的传播面",
    "V61.1.5.1": "入站路径的独立性",
    "V61.1.5.2": "溢出后的代码跳转",
    "V61.1.8.2": "声誉机制的作用",
}

row_re = re.compile(
    r"^\|\s*(V\d+\.\d+\.\d+\.\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$"
)
BADCH = set('<>:"/\\|?*')


def parse_sample(vol: int) -> dict[str, dict]:
    p = WAVE / f"008-10-V{vol}第1章五候选全章.md"
    out: dict[str, dict] = {}
    for ln in p.read_text(encoding="utf-8").split("\n"):
        m = row_re.match(ln.strip())
        if not m:
            continue
        sid, old, cands, dims = m.groups()
        cl = [c.strip() for c in cands.split("／") if c.strip()]
        pick = cl[0]
        fix_from = None
        if sid in C8B_FIX:
            fix_from = pick
            pick = C8B_FIX[sid]
            assert pick in cl, f"{sid} 订正题不在候选内：{pick}"
        out[sid] = {"old": old, "pick": pick, "fix_from": fix_from, "cands": cl, "dims": dims}
    return out


def tail2(title: str) -> str:
    t = "".join(title.split())
    return t[-2:] if len(t) >= 2 else t


def vol_dir(vol: int) -> Path:
    hits = list(OUTLINE.glob(f"第{vol}卷*"))
    assert len(hits) == 1, f"V{vol} 卷目录命中 {len(hits)}：{hits}"
    return hits[0]


def locate_md(vol: int, sid: str, old_title: str) -> Path:
    parts = sid.split(".")[1:]  # [ch, sec, sub]
    ch, sec = int(parts[0]), f"{parts[0]}.{parts[1]}"
    subs = ".".join(parts)
    vd = vol_dir(vol)
    chd = list(vd.glob(f"第{ch}章*"))
    assert len(chd) == 1, f"{sid} 章目录命中 {len(chd)}"
    sed = list(chd[0].glob(f"{sec}-*"))
    assert len(sed) == 1, f"{sid} 节目录命中 {len(sed)}"
    exact = sed[0] / f"{subs}-{old_title}.md"
    if exact.is_file():
        return exact
    cands = list(sed[0].glob(f"{subs}-*.md"))
    assert len(cands) == 1, f"{sid} 小节文件命中 {len(cands)}：{[c.name for c in cands]}"
    return cands[0]


def main() -> None:
    report: dict = {"apply": APPLY, "vols": {}}
    fails: list[str] = []
    for vol in VOLS:
        tsv = TD / f"V{vol:02d}.tsv"
        raw = tsv.read_text(encoding="utf-8")
        lines = raw.split("\n")
        hdr = lines[0].split("\t")
        ti, si, sti = hdr.index("title"), hdr.index("subsection_id"), hdr.index("status")
        has_pre = "status_pre008" in hdr
        picks = parse_sample(vol)
        rows = []
        seen = set()
        for ln in lines[1:]:
            if not ln.strip():
                continue
            f = ln.split("\t")
            sid = f[si]
            seen.add(sid)
            if not has_pre:
                f.append(f[sti])  # status_pre008 = 原 status
            else:
                f[hdr.index("status_pre008")] = f[sti]
            if sid in picks:
                assert f[ti] == picks[sid]["old"], f"{sid} tsv 旧题不符：{f[ti]!r} vs {picks[sid]['old']!r}"
                f[ti] = picks[sid]["pick"]
                f[sti] = "final"
            rows.append(f)
        miss = [s for s in picks if s not in seen]
        if miss:
            fails.append(f"V{vol}: tsv 缺 {len(miss)} 行 {miss[:3]}")
        new_hdr = hdr if has_pre else hdr + ["status_pre008"]
        out_txt = "\t".join(new_hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"
        # C8b 复算
        from collections import Counter
        tc = Counter(tail2(r[ti]) for r in rows)
        over = {k: v for k, v in tc.items() if v > 3}
        # 文件名非法字符检查（仅真改题）
        for s, d in picks.items():
            if d["pick"] != d["old"] and BADCH & set(d["pick"]):
                fails.append(f"{s} 新题含非法文件名字符：{d['pick']}")
        # 树件定位与 H1 预检（真改题才改名；拟选=旧题者复核维持）
        md_changes = []
        maint = [s for s, d in picks.items() if d["pick"] == d["old"]]
        for s, d in picks.items():
            if d["pick"] == d["old"]:
                continue
            p = locate_md(vol, s, d["old"])
            txt = p.read_text(encoding="utf-8")
            h1_old = f"# {'.'.join(s.split('.')[1:])} {d['old']}"
            if h1_old not in txt:
                fails.append(f"{s} H1 不匹配：{p.name}")
            newname = f"{'.'.join(s.split('.')[1:])}-{d['pick']}.md"
            md_changes.append({"sid": s, "from": p.name, "to": newname, "path": str(p)})
        # title.ok 预检
        okp = TD / "approved" / f"V{vol:02d}.title.ok"
        old_ok = okp.read_text(encoding="utf-8") if okp.is_file() else ""
        new_sha = hashlib.sha256(out_txt.encode("utf-8")).hexdigest()
        fix_n = sum(1 for s in picks if picks[s]["fix_from"])
        note = (
            f"note=008-10 T311 V{vol:02d} 第1章 {len(picks)} 题落账（status_pre008 存原 final；"
            f"C8b 尾簇订正 {fix_n} 题；单评口径 008-10）"
        )
        report["vols"][f"V{vol:02d}"] = {
            "tsv_rows": len(rows), "replaced": len(picks), "renamed": len(picks) - len(maint),
            "maintained": len(maint), "maint_ids": maint, "c8b_over": over,
            "old_sha_prefix": old_ok.split("ledger_sha256=")[1].split("\n")[0][:12] if "ledger_sha256=" in old_ok else "",
            "new_sha": new_sha, "md_changes": md_changes, "note": note,
        }
        if APPLY:
            tsv.write_text(out_txt, encoding="utf-8", newline="\n")
            ok_txt = (
                f"kind=title\nvol=V{vol:02d}\ntitle_count={len(rows)}\nledger_sha256={new_sha}\n"
                f"approved_by=ykla\napproved_at={TODAY}\n{note}\n"
            )
            okp.write_text(ok_txt, encoding="utf-8", newline="\n")
            for ch in md_changes:
                p = Path(ch["path"])
                txt = p.read_text(encoding="utf-8")
                d = picks[ch["sid"]]
                subs = ".".join(ch["sid"].split(".")[1:])
                txt = txt.replace(f"# {subs} {d['old']}", f"# {subs} {d['pick']}", 1)
                p.write_text(txt, encoding="utf-8", newline="\n")
                np = p.parent / ch["to"]
                if np.exists():
                    fails.append(f"{ch['sid']} 目标文件已存在：{np.name}")
                else:
                    p.rename(np)
    outp = ROOT / "script" / "_t311_g10_land_report.json"
    outp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for v, r in report["vols"].items():
        print(f"{v}: rows={r['tsv_rows']} picked={r['replaced']} renamed={r['renamed']} maint={r['maintained']} c8b_over={r['c8b_over']} "
              f"sha {r['old_sha_prefix']}→{r['new_sha'][:12]}")
    print("FAILS:", len(fails))
    for f_ in fails[:20]:
        print(" -", f_)
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
