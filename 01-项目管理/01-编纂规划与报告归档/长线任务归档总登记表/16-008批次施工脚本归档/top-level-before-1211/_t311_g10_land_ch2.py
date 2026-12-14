#!/usr/bin/env python3
"""T311 第 2 章批落账（008-10）：八卷第 2 章 252 题 → tsv + 树件改名 + title.ok 重签。

样本源：wave1/008-10-V{vol}第2章*.md（V14/V61 分前后段两文件）。
dry-run 默认；--apply 写盘。C8b 预检已清零，无 C8B_FIX。
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
OUTLINE = ROOT / "05-卷册大纲"
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
APPLY = "--apply" in sys.argv
TODAY = "2026-12-07"
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]
BADCH = set('<>:"/\\|?*')
row_re = re.compile(r"^\|\s*(V\d+\.\d+\.\d+\.\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")


def parse_samples(vol: int) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in sorted(WAVE.glob(f"008-10-V{vol}第2章*.md")):
        for ln in p.read_text(encoding="utf-8").split("\n"):
            m = row_re.match(ln.strip())
            if not m:
                continue
            sid, old, cands, dims = m.groups()
            cl = [c.strip() for c in cands.split("／") if c.strip()]
            assert sid not in out, f"{sid} 重复出现在多个样本"
            out[sid] = {"old": old, "pick": cl[0], "cands": cl, "dims": dims, "src": p.name}
    return out


def tail2(t: str) -> str:
    t = "".join(t.split())
    return t[-2:] if len(t) >= 2 else t


def vol_dir(vol: int) -> Path:
    h = list(OUTLINE.glob(f"第{vol}卷*"))
    assert len(h) == 1, f"V{vol} 卷目录 {len(h)}"
    return h[0]


def locate_md(vol: int, sid: str, old_title: str) -> Path:
    parts = sid.split(".")[1:]
    ch, sec = int(parts[0]), f"{parts[0]}.{parts[1]}"
    subs = ".".join(parts)
    chd = list(vol_dir(vol).glob(f"第{ch}章*"))
    assert len(chd) == 1, f"{sid} 章目录 {len(chd)}"
    sed = list(chd[0].glob(f"{sec}-*"))
    assert len(sed) == 1, f"{sid} 节目录 {len(sed)}"
    exact = sed[0] / f"{subs}-{old_title}.md"
    if exact.is_file():
        return exact
    cands = list(sed[0].glob(f"{subs}-*.md"))
    assert len(cands) == 1, f"{sid} 文件 {len(cands)}"
    return cands[0]


def main() -> None:
    report: dict = {"apply": APPLY, "vols": {}}
    fails: list[str] = []
    for vol in VOLS:
        tsv = TD / f"V{vol:02d}.tsv"
        lines = tsv.read_text(encoding="utf-8").split("\n")
        hdr = lines[0].split("\t")
        ti, si, sti = hdr.index("title"), hdr.index("subsection_id"), hdr.index("status")
        has_pre = "status_pre008" in hdr
        picks = parse_samples(vol)
        rows, seen = [], set()
        for ln in lines[1:]:
            if not ln.strip():
                continue
            f = ln.split("\t")
            sid = f[si]
            seen.add(sid)
            if not has_pre:
                f.append(f[sti])
            else:
                f[hdr.index("status_pre008")] = f[sti]
            if sid in picks:
                assert f[ti] == picks[sid]["old"], f"{sid} 旧题不符"
                f[ti] = picks[sid]["pick"]
                f[sti] = "final"
            rows.append(f)
        miss = [s for s in picks if s not in seen]
        if miss:
            fails.append(f"V{vol} 缺 {len(miss)} 行 {miss[:3]}")
        new_hdr = hdr if has_pre else hdr + ["status_pre008"]
        out_txt = "\t".join(new_hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"
        tc = Counter(tail2(r[ti]) for r in rows)
        over = {k: v for k, v in tc.items() if v > 3}
        for s, d in picks.items():
            if d["pick"] != d["old"] and BADCH & set(d["pick"]):
                fails.append(f"{s} 非法文件名字符")
        md_changes, maint = [], []
        for s, d in picks.items():
            if d["pick"] == d["old"]:
                maint.append(s)
                continue
            p = locate_md(vol, s, d["old"])
            txt = p.read_text(encoding="utf-8")
            subs = ".".join(s.split(".")[1:])
            if f"# {subs} {d['old']}" not in txt:
                fails.append(f"{s} H1 不匹配")
                continue
            md_changes.append({"sid": s, "from": p.name, "path": str(p), "d": d})
        okp = TD / "approved" / f"V{vol:02d}.title.ok"
        old_ok = okp.read_text(encoding="utf-8") if okp.is_file() else ""
        new_sha = hashlib.sha256(out_txt.encode("utf-8")).hexdigest()
        fix_n = sum(1 for s in picks if picks[s]["pick"] != picks[s]["old"])
        note = (f"note=008-10 T311 V{vol:02d} 第2章 {len(picks)} 题落账（status_pre008 存原 final；"
                f"C8b 预检零超限；单评口径 008-10；U-16 维持 {len(maint)} 题见任务书）")
        report["vols"][f"V{vol:02d}"] = {
            "tsv_rows": len(rows), "picked": len(picks), "renamed": len(md_changes),
            "maintained": len(maint), "c8b_over": over, "new_sha": new_sha,
            "old_sha_prefix": old_ok.split("ledger_sha256=")[1].split("\n")[0][:12] if "ledger_sha256=" in old_ok else "",
            "note": note,
        }
        if APPLY:
            tsv.write_text(out_txt, encoding="utf-8", newline="\n")
            ok_txt = (f"kind=title\nvol=V{vol:02d}\ntitle_count={len(rows)}\nledger_sha256={new_sha}\n"
                      f"approved_by=ykla\napproved_at={TODAY}\n{note}\n")
            okp.write_text(ok_txt, encoding="utf-8", newline="\n")
            for ch in md_changes:
                p = Path(ch["path"])
                d = ch["d"]
                subs = ".".join(ch["sid"].split(".")[1:])
                txt = p.read_text(encoding="utf-8")
                txt = txt.replace(f"# {subs} {d['old']}", f"# {subs} {d['pick']}", 1)
                p.write_text(txt, encoding="utf-8", newline="\n")
                np = p.parent / f"{'.'.join(ch['sid'].split('.')[1:])}-{d['pick']}.md"
                if np.exists():
                    fails.append(f"{ch['sid']} 目标已存在")
                else:
                    p.rename(np)
    (ROOT / "script" / "_t311_g10_land_ch2_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for v, r in report["vols"].items():
        print(f"{v}: rows={r['tsv_rows']} picked={r['picked']} renamed={r['renamed']} "
              f"maint={r['maintained']} c8b_over={r['c8b_over']} sha {r['old_sha_prefix']}→{r['new_sha'][:12]}")
    print("FAILS:", len(fails))
    for f_ in fails[:20]:
        print(" -", f_)
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
