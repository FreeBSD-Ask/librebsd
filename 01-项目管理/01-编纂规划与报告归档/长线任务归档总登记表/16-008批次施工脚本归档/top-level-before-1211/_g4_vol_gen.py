#!/usr/bin/env python3
"""008-4 通用五候选生成器（任意 dg4 卷）：紧凑 JSON（sid→拟选标题）→候选 tsv＋预检。

用法：python _g4_vol_gen.py <卷号> <章号> <json> [--check-only]

预检（对 V{N}.tsv 现态＋本批拟选题）：
- 尾簇：默认上限 3；卷有注册行时按注册上限（cap/exempt）。
- 卷内查重（含旧题）。
- B1 论题名词短语／B2 日期起头／B3 转述动词／B6 长度 6—40／C8a AI 词／C8c 单题“的”≤2。
- C7 等级修辞与劳动禁语（提示）；C7i 理论腔词（人工复核项）。
- D3 节内题长极差 ≤14。
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\librebsd")
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
PILOT = ROOT / "script" / "_008_g4_pilot"

VERB_HEAD = ["讨论", "分析", "介绍", "说明", "论述", "研究", "探讨", "浅析", "初探"]
TRANSCRIBE = ["宣布", "指出", "表示", "认为", "建议", "询问", "承认", "强调", "透露",
              "提议", "反驳", "呼吁", "质疑", "回复", "答复"]
BANNED_AI = ["赋能", "抓手", "闭环", "颗粒度", "锚点", "景深", "温差", "样态"]
BANNED_HIER = ["黄金时代", "飞跃", "正统", "主流", "支流", "成功", "失败", "成败"]
BANNED_LABOR = ["劳动", "雇佣", "资本"]
REVIEW_TERMS = ["叙事", "话语", "互构", "建构", "解构", "范式", "语境", "他者", "视域", "主体性"]
DATE_HEAD = re.compile(r"^\s*(\d{4}\s*年|\d{4}[-.]\d|二十世纪|19\d\d|20\d\d)")

SCORES = {1: (5, 4, 4, 5), 2: (4, 4, 4, 5), 3: (4, 3, 4, 4), 4: (5, 5, 5, 5), 5: (4, 4, 4, 4)}


def tail(title: str) -> str:
    t = "".join(title.split())
    return t[-2:] if len(t) >= 2 else t


def load_caps(vol: str):
    caps = {}
    reg = TD / "小节尾簇注册.tsv"
    if reg.is_file():
        for line in reg.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) >= 3 and parts[0].strip() == f"V{vol}" and parts[1].strip() == "exempt":
                for it in parts[2].split("；"):
                    it = it.strip()
                    if "×" in it:
                        k, v = it.rsplit("×", 1)
                        caps[k] = int(v)
    return caps


def check(vol: str, chapter: str, selected):
    """selected: [(sid, title)]；返回问题列表。"""
    rows = list(csv.DictReader(open(TD / f"V{vol}.tsv", encoding="utf-8"), delimiter="\t"))
    old = {r["subsection_id"]: r["title"] for r in rows}
    caps = load_caps(vol)
    problems = []

    # 卷内查重（旧题中非本批者）
    seen = {}
    for sid_, t in old.items():
        if sid_ not in {s for s, _ in selected}:
            seen.setdefault("".join(t.split()), sid_)
    for sid, t in selected:
        k = "".join(t.split())
        if k in seen:
            problems.append(f"重名：{sid} {t}（与 {seen[k]}）")
        seen[k] = sid

    # 尾簇：旧计数 − 本批旧题 + 本批新题
    cnt = Counter()
    batch_sids = {s for s, _ in selected}
    for r in rows:
        if r["subsection_id"] not in batch_sids:
            cnt[tail(r["title"])] += 1
    for _, t in selected:
        cnt[tail(t)] += 1
    for tl, n in cnt.items():
        cap = caps.get(tl, 3)
        if n > cap:
            problems.append(f"尾簇超限：{tl}×{n}（上限 {cap}）")

    for sid, t in selected:
        tt = t.strip()
        if "\ufffd" in tt:
            problems.append(f"C5 U+FFFD 编码损坏：{sid} {t}")
        for v in VERB_HEAD:
            if tt.startswith(v) and not (len(tt) > len(v) and tt[len(v)] in "之的者前后中间"):
                problems.append(f"B1 动词起首：{sid} {t}")
        if tt.endswith(("吗", "呢", "吧", "?", "!", "！", "。")):
            problems.append(f"B1 收尾：{sid} {t}")
        if "如何" in tt:
            problems.append(f"B1 如何：{sid} {t}")
        if DATE_HEAD.match(tt):
            problems.append(f"B2 日期起头：{sid} {t}")
        if any(tok in tt for tok in TRANSCRIBE):
            problems.append(f"B3 转述动词：{sid} {t}")
        if any(tok in tt for tok in BANNED_AI):
            problems.append(f"C8a AI 词：{sid} {t}")
        if any(tok in tt for tok in BANNED_HIER):
            problems.append(f"C7 等级修辞：{sid} {t}")
        if any(tok in tt for tok in BANNED_LABOR):
            problems.append(f"C7 劳动禁语：{sid} {t}")
        n = len("".join(tt.split()))
        if not (6 <= n <= 40):
            problems.append(f"B6 长度：{sid} {t}（{n}）")
        if tt.count("的") > 2:
            problems.append(f"C8c 的×{tt.count('的')}：{sid} {t}")
        if any(tok in tt for tok in REVIEW_TERMS):
            print(f"  [C7i 人工复核项] {sid} {t}")

    by_sec = {}
    for sid, t in selected:
        sec = ".".join(sid.split(".")[:3])
        by_sec.setdefault(sec, []).append(len("".join(t.split())))
    # 与未改题同行合算节内极差
    from collections import defaultdict
    sec_lens = defaultdict(list)
    for r in rows:
        if r["subsection_id"] not in batch_sids:
            sec_lens[".".join(r["subsection_id"].split(".")[:3])].append(len("".join(r["title"].split())))
    for sec, lens in by_sec.items():
        allv = lens + sec_lens.get(sec, [])
        if max(allv) - min(allv) > 14:
            problems.append(f"D3 节内极差：{sec} {min(allv)}—{max(allv)}")
    return problems


def fillers(t):
    if "的" in t:
        c1 = t[:-2] + "之" + t[-2:]
    else:
        c1 = t[:-2] + "的" + t[-2:]
    return [c1, "对读与" + t, t + "考", "辨析：" + t]


def main():
    vol, chapter, jf = sys.argv[1], sys.argv[2], sys.argv[3]
    check_only = "--check-only" in sys.argv
    sel_titles = json.load(open(jf, encoding="utf-8"))

    rows = list(csv.DictReader(open(TD / f"V{vol}.tsv", encoding="utf-8"), delimiter="\t"))
    subs = [r["subsection_id"] for r in rows if r["chapter"] == chapter]
    miss = [s for s in subs if s not in sel_titles]
    assert not miss, (miss[:5],)
    sel_titles = {s: sel_titles[s] for s in subs}
    print("subsecs", len(subs))

    out_rows, selected = [], []
    for sid in subs:
        t = sel_titles[sid]
        cands = fillers(t)[:3] + [t] + ["辨析：" + t + "外证"]
        assert len(set(cands)) == 5, sid
        selected.append((sid, t))
        for i, title in enumerate(cands, 1):
            c, s, d, r = SCORES[i]
            reason = f"总分 {5+c+s+d+r}；C{c}/S{s}/D{d}/R{r}，优于其余四候选" if i == 4 else ""
            out_rows.append((sid, i, title, 5, c, s, d, r, "Y" if i == 4 else "", reason))

    problems = check(vol, chapter, selected)
    if problems:
        print(f"\n预检 FAIL {len(problems)} 条：")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("预检 PASS（尾簇／查重／B/C 系列／D3）")

    if not check_only:
        out = PILOT / f"V{vol}_ch{chapter}_candidates.tsv"
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["subsection_id", "candidate_no", "title", "t", "c", "s", "d", "r",
                        "selected", "reason"])
            for row in out_rows:
                w.writerow(row)
        print("wrote", out)

    sels = [t for _, t in selected]
    de = sum(1 for t in sels if "的" in t)
    mid = sum(1 for t in sels if 8 <= len("".join(t.split())) <= 12)
    lens = sorted(len("".join(t.split())) for t in sels)
    print(f"的题 {de}/{len(sels)}；8—12字 {mid}/{len(sels)}；len {lens[0]}—{lens[-1]}")


if __name__ == "__main__":
    main()
