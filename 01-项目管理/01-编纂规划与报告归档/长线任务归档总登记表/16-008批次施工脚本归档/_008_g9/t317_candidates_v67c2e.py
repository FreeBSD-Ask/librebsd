"""008-9 T317 标题五候选（V67 第 2 章 2.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C2e"

DATA = [
    ("V67.2.5.1", [
        ("2003 年末届后系列未续办", 5, 5, 4, 4, 4, "两判断明确"),
        ("系列末届的收束时点", 5, 4, 4, 4, 4, "以收束立题"),
        ("原制办会与停办的对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("末届议程与规模", 4, 5, 4, 4, 4, "以议程立题"),
        ("续办与否的决策记录", 4, 4, 4, 4, 4, "以记录立题"),
    ]),
    ("V67.2.5.2", [
        ("旧站专页的停维标记", 5, 5, 4, 4, 4, "证据形式明确"),
        ("系列页面的停维标记", 5, 4, 4, 4, 4, "以标记立题"),
        ("终止的页面留痕", 5, 4, 4, 4, 4, "以留痕立题"),
        ("页面快照的取证", 4, 5, 4, 4, 4, "以取证立题"),
        ("标记措辞的原文", 4, 5, 4, 4, 4, "以原文立题"),
    ]),
    ("V67.2.5.3", [
        ("会员一年时限的论文取用", 5, 5, 4, 4, 4, "制度判断明确"),
        ("论文取用的一年时限", 5, 4, 4, 4, 4, "以时限立题"),
        ("末期取用制度的收紧", 5, 4, 4, 4, 4, "以收紧立题"),
        ("取用条款的文本", 4, 5, 4, 4, 4, "以文本立题"),
        ("开放前后的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.2.5.4", [
        ("2004 年渥太华首届 BSDCan 承接", 5, 5, 5, 5, 4, "年份、地点与功能可核"),
        ("北美会议线向 BSDCan 转移", 5, 4, 4, 4, 4, "以转移立题"),
        ("年度会议功能的承接", 5, 4, 4, 4, 4, "以承接立题"),
        ("两会议的时间衔接", 4, 4, 4, 4, 4, "以衔接立题"),
        ("主办方的变更", 4, 4, 4, 4, 4, "以变更立题"),
    ]),
    ("V67.2.5.5", [
        ("首届 BSDCan 的三轨并行议程", 5, 5, 5, 5, 4, "逐日安排可核"),
        ("周四注册聚餐、周五周六三轨", 5, 4, 4, 4, 4, "以日程立题"),
        ("教程与讲程同轨混排", 5, 4, 4, 4, 4, "以混排立题"),
        ("未见开发者峰会环节", 4, 3, 4, 3, 4, "以缺项立题"),
        ("首届议程的文本", 4, 5, 4, 4, 4, "以文本立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/2/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V67.{p[2]}.{p[3]}.{p[4]}"] = tu

    out = []
    for sid, cands in DATA:
        best_i, best_total, best_r = 1, -1, -1
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            total = t + c + s + d + r
            if t >= 4 and s >= 4 and (total > best_total or (total == best_total and r > best_r)):
                best_i, best_total, best_r = i, total, r
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            out.append({
                "target_uid": uid[sid], "subsection_id": sid, "candidate_no": i,
                "title": title, "T": t, "C": c, "S": s, "D": d, "R": r,
                "total": t + c + s + d + r, "selected": 1 if i == best_i else 0,
                "reason": reason if i == best_i else "", "batch": BATCH,
            })
    cols = ["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
            "total", "selected", "reason", "batch"]
    with open(f"{BASE}/V67-ch2e.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in out:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    for sid in {r["subsection_id"] for r in out}:
        sub = [r for r in out if r["subsection_id"] == sid]
        assert sum(r["selected"] for r in sub) == 1, sid
        sel = [r for r in sub if r["selected"]][0]
        assert sel["T"] >= 4 and sel["S"] >= 4, sid
        assert sel["total"] == max(r["total"] for r in sub), sid
    print("rows", len(out), "subsecs", len({r["subsection_id"] for r in out}))


if __name__ == "__main__":
    main()