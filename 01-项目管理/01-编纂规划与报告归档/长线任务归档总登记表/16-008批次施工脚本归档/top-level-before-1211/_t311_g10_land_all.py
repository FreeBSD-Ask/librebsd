#!/usr/bin/env python3
"""T311 批量落账（008-10）：把各卷所有呈审件的拟选题落到 title-design/V{NN}.tsv。

按卷处理：读取该卷全部样本文件，已落账行（tsv 题＝拟选）跳过，
未落账行（tsv 题＝旧题）应用；合并后按全卷预验 C8b 尾簇与 J1 长度。
拟选＝旧题者按“维持”处理（不改名）。
dry-run 默认；--apply 写盘；--vol N 只处理某卷。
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
ONLY = None
if "--vol" in sys.argv:
    ONLY = int(sys.argv[sys.argv.index("--vol") + 1])
TODAY = "2026-12-08"
VOLS = [14, 24, 26, 39, 42, 52, 61, 73]
BADCH = set('<>:"/\\|?*')
row_re = re.compile(r"^\|\s*(V\d+\.\d+\.\d+\.\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")


def tail2(t: str) -> str:
    t = "".join(t.split())
    return t[-2:] if len(t) >= 2 else t


def vol_dir(vol: int) -> Path:
    h = list(OUTLINE.glob(f"第{vol}卷*"))
    assert len(h) == 1, f"V{vol} 卷目录 {len(h)}"
    return h[0]


def locate_md(vol: int, sid: str, old_title: str) -> Path:
    parts = sid.split(".")[1:]
    ch, sec, subs = int(parts[0]), f"{parts[0]}.{parts[1]}", ".".join(parts)
    chd = list(vol_dir(vol).glob(f"第{ch}章*"))
    assert len(chd) == 1, f"{sid} 章目录 {len(chd)}"
    sed = list(chd[0].glob(f"{sec}-*"))
    assert len(sed) == 1, f"{sid} 节目录 {len(sed)}"
    exact = sed[0] / f"{subs}-{old_title}.md"
    if exact.is_file():
        return exact
    cands = list(sed[0].glob(f"{subs}-*.md"))
    assert len(cands) == 1, f"{sid} 文件命中 {len(cands)}：{[c.name for c in cands]}"
    return cands[0]


def main() -> None:
    summary = {}
    fails_all = []
    for vol in VOLS:
        if ONLY and vol != ONLY:
            continue
        tsv = TD / f"V{vol:02d}.tsv"
        lines = tsv.read_text(encoding="utf-8").split("\n")
        hdr = lines[0].split("\t")
        ti, si, sti = hdr.index("title"), hdr.index("subsection_id"), hdr.index("status")
        pi = hdr.index("status_pre008") if "status_pre008" in hdr else None
        rows = [ln.split("\t") for ln in lines[1:] if ln.strip()]
        byid = {r[si]: r for r in rows}
        planned, already, maint, fails = {}, 0, [], []
        for sp in sorted(WAVE.glob(f"008-10-V{vol}第*.md")):
            if "卷域综合组任务书" in sp.name:
                continue
            for ln in sp.read_text(encoding="utf-8").split("\n"):
                m = row_re.match(ln.strip())
                if not m:
                    continue
                sid, old, cands, dims = m.groups()
                if sid not in byid:
                    fails.append(f"{sid} 不在 V{vol:02d}.tsv")
                    continue
                cur = byid[sid][ti]
                pick = [c.strip() for c in cands.split("／") if c.strip()][0]
                if cur == old:
                    if pick == old:
                        maint.append(sid)
                    else:
                        if sid in planned and planned[sid][1] != pick:
                            fails.append(f"{sid} 多处样本拟选不一致")
                        planned[sid] = (old, pick, sp.name)
                else:
                    # 已落账且被 C8b／B3 订正过：tsv 题既非旧题也非本拟选，跳过
                    already += 1
        # 预验合并后全卷
        merged = {r[si]: r[ti] for r in rows}
        for sid, (old, pick, _) in planned.items():
            merged[sid] = pick
        tc = Counter(tail2(t) for t in merged.values())
        over = {k: v for k, v in tc.items() if v > 3}
        for sid, (old, pick, _) in planned.items():
            if BADCH & set(pick):
                fails.append(f"{sid} 非法文件名字符：{pick}")
            if len("".join(pick.split())) < 8:
                fails.append(f"{sid} 短题 {len(''.join(pick.split()))}：{pick}")
        summary[f"V{vol:02d}"] = {
            "planned": len(planned), "already": already, "maintained": len(maint),
            "c8b_over_after": over, "fails": len(fails),
        }
        fails_all.extend(fails)
        if fails:
            print(f"V{vol:02d}: 预检 FAIL {len(fails)} 处，跳过写盘")
            for x in fails[:10]:
                print("  -", x)
            continue
        if APPLY and planned:
            for sid, (old, pick, _) in planned.items():
                r = byid[sid]
                r[ti] = pick
                r[sti] = "final"
                if pi is not None and not r[pi]:
                    r[pi] = "final"
            out_txt = "\t".join(hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"
            tsv.write_text(out_txt, encoding="utf-8", newline="\n")
            sha = hashlib.sha256(out_txt.encode("utf-8")).hexdigest()
            okp = TD / "approved" / f"V{vol:02d}.title.ok"
            n = len(rows)
            ok_txt = (f"kind=title\nvol=V{vol:02d}\ntitle_count={n}\nledger_sha256={sha}\n"
                      f"approved_by=ykla\napproved_at={TODAY}\n"
                      f"note=008-10 T311 批量落账（ch3 起，{len(planned)} 题；单评口径 008-10）\n")
            okp.write_text(ok_txt, encoding="utf-8", newline="\n")
            # 树件改名＋H1
            ren = 0
            for sid, (old, pick, _) in planned.items():
                p = locate_md(vol, sid, old)
                txt = p.read_text(encoding="utf-8")
                subs = ".".join(sid.split(".")[1:])
                h1o, h1n = f"# {subs} {old}", f"# {subs} {pick}"
                if h1o in txt:
                    txt = txt.replace(h1o, h1n, 1)
                    p.write_text(txt, encoding="utf-8", newline="\n")
                np = p.parent / f"{subs}-{pick}.md"
                if p != np:
                    if np.exists():
                        fails_all.append(f"{sid} 目标已存在 {np.name}")
                    else:
                        p.rename(np)
                        ren += 1
            summary[f"V{vol:02d}"]["renamed"] = ren
    outp = ROOT / "script" / "_t311_g10_land_all_report.json"
    outp.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    for v, r in summary.items():
        print(f"{v}: planned={r['planned']} already={r['already']} maint={r['maintained']} "
              f"c8b_over={r['c8b_over_after']} renamed={r.get('renamed','-')} fails={r['fails']}")
    print("TOTAL FAILS:", len(fails_all))


if __name__ == "__main__":
    main()
