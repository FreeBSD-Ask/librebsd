"""V01 第 4 章 T317 候选自检：结构／择优／旧题避让／第三十九件轻量判据／尾簇预算。

只读；输出选中题与拟落账行，不改台账。判据口径对齐
`rust/crates/dbtool/src/audit_title_consistency.rs`（B1/B3/B5/B6/C1/C2/C3/C5/C7/C8b/C8c/F2）。
"""

import collections
import csv
import re
import sys

LEDGER = sys.argv[3] if len(sys.argv) > 3 else "05-卷册大纲/映射/title-design/V01.tsv"
CAND = sys.argv[1] if len(sys.argv) > 1 else "05-卷册大纲/映射/title-design/title_candidate/V01-ch4.tsv"
CHAPTER = sys.argv[2] if len(sys.argv) > 2 else "4"

TRANSCRIBE = ["宣布", "指出", "表示", "认为", "建议", "询问", "承认", "强调", "透露",
              "提议", "反驳", "呼吁", "质疑", "回复", "答复"]
WORKER = ["未判定", "待定", "杂项", "空模板件", "属英文原件", "属引文原件"]
BANNED_TITLE = ["谱系", "一刻哲学", "构造哲学"]
BANNED_HIER = ["黄金时代", "飞跃", "正统", "主流", "支流", "成功", "失败", "成败"]
BANNED_INEV = ["历史必然", "必然趋势", "必然胜利", "必然失败", "必然成功", "必然产生",
               "必然结果", "必然结局", "必然取代", "必然规律", "必然命运"]
BANNED_LABOR = ["劳动", "雇佣", "资本"]
BANNED_AI = ["赋能", "抓手", "闭环", "颗粒度", "锚点", "景深", "温差", "样态"]


def tlen(t):
    return len(t.replace(" ", ""))


def load_ledger():
    with open(LEDGER, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    return rows


def load_cand():
    with open(CAND, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def main():
    led = load_ledger()
    cand = load_cand()
    issues = []

    ch4 = [r for r in led if r["chapter"] == CHAPTER]
    if not ch4:
        issues.append("章行数为零")
    by_sid = collections.OrderedDict()
    for r in cand:
        by_sid.setdefault(r["subsection_id"], []).append(r)
    if list(by_sid) != [r["subsection_id"] for r in ch4]:
        issues.append("候选小节序列与台账第 4 章不一致")
    old_title = {r["subsection_id"]: r["title"] for r in ch4}
    src_map = {r["subsection_id"]: [x for x in r["sources"].split(";") if x] for r in ch4}

    selected = {}
    for sid, rs in by_sid.items():
        if len(rs) != 5:
            issues.append(f"{sid} 候选 {len(rs)} 行 != 5")
        nos = sorted(int(r["candidate_no"]) for r in rs)
        if nos != [1, 2, 3, 4, 5]:
            issues.append(f"{sid} candidate_no 异常 {nos}")
        sel = [r for r in rs if r["selected"] == "1"]
        if len(sel) != 1:
            issues.append(f"{sid} selected 数 {len(sel)} != 1")
            continue
        s = sel[0]
        selected[sid] = s
        for r in rs:
            if int(r["total"]) != sum(int(r[k]) for k in ("T", "C", "S", "D", "R")):
                issues.append(f"{sid}#{r['candidate_no']} total 与五维和不符")
            if r["title"] == old_title[sid]:
                issues.append(f"{sid}#{r['candidate_no']} 与旧题相同")
        if int(s["T"]) < 4 or int(s["S"]) < 4:
            issues.append(f"{sid} 选中题 T/S < 4")
        tops = sorted(rs, key=lambda r: (-int(r["total"]), -int(r["R"])))
        if tops[0]["candidate_no"] != s["candidate_no"]:
            issues.append(f"{sid} 选中题非总分最高")
        elif len(tops) > 1 and int(tops[0]["total"]) == int(tops[1]["total"]) \
                and int(tops[0]["R"]) == int(tops[1]["R"]):
            issues.append(f"{sid} 首位并列且 R 相同（须人裁）")

    # 选中题判据
    seen_titles = collections.defaultdict(list)
    for r in led:
        if r["chapter"] != CHAPTER:
            seen_titles[r["title"]].append(r["subsection_id"])
    for sid, s in selected.items():
        t = s["title"]
        st = t.strip()
        if t != st or "  " in t:
            issues.append(f"{sid} 空白异常")
        if any(ch in t for ch in "「」『』\"'"):
            issues.append(f"{sid} 引号非法")
        if any(ch in t for ch in ",;:!?"):
            issues.append(f"{sid} ASCII 句读")
        if re.search(r"[A-Za-z0-9][\u4e00-\u9fff]|[\u4e00-\u9fff][A-Za-z0-9]", t):
            issues.append(f"{sid} 中英/中数紧邻无空格")
        if not (6 <= tlen(t) <= 40):
            issues.append(f"{sid} 长度 {tlen(t)} 越界")
        if st.endswith(tuple("吗呢吧!！。")) or "如何" in t:
            issues.append(f"{sid} B1 非名词短语收尾")
        if re.match(r"^\d{4}", st):
            issues.append(f"{sid} B2 日期起头")
        for w in TRANSCRIBE:
            if w in t:
                issues.append(f"{sid} B3 转述动词 {w}")
        for w in WORKER:
            if w in t:
                issues.append(f"{sid} B5 工序词 {w}")
        for w in BANNED_TITLE + BANNED_HIER + BANNED_INEV + BANNED_LABOR + BANNED_AI:
            if w in t:
                issues.append(f"{sid} C7/C8a 禁词 {w}")
        if t.count("的") > 2:
            issues.append(f"{sid} C8c 的×{t.count('的')}")
        srcs = src_map.get(sid, [])
        if re.search(r"[A-Za-z]{2,}|\d{4}", t) and len(srcs) < 3:
            issues.append(f"{sid} F2 专名题源数 {len(srcs)} < 3")
        if t in seen_titles:
            issues.append(f"{sid} 与 {seen_titles[t]} 重题")

    # 尾簇预算：全卷 370 行，第 4 章替换为选中题
    tails = collections.Counter()
    ids = collections.defaultdict(list)
    for r in led:
        title = selected[r["subsection_id"]]["title"] if r["subsection_id"] in selected else r["title"]
        tt = title.replace(" ", "")
        if len(tt) >= 2:
            tail = tt[-2:]
            tails[tail] += 1
            ids[tail].append(r["subsection_id"])
    over = {k: v for k, v in tails.items() if v > 3}
    for tail, n in sorted(over.items(), key=lambda x: -x[1]):
        issues.append(f"C8b 尾“{tail}”×{n}：{ids[tail]}")

    print(f"小节 {len(by_sid)}；候选 {len(cand)} 行；选中 {len(selected)}")
    print(f"尾簇超限 {len(over)} 处")
    if issues:
        print("问题：")
        for i in issues:
            print("  -", i)
        sys.exit(1)
    print("自检 PASS")
    for sid, s in selected.items():
        print(f"{sid}\t{s['title']}")


if __name__ == "__main__":
    main()