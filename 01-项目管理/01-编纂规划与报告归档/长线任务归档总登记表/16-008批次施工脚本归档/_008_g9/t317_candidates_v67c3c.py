"""008-9 T317 标题五候选（V67 第 3 章 3.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C3c"

DATA = [
    ("V67.3.3.1", [
        ("2001 至 2023 年历届城市序列", 5, 5, 4, 4, 4, "年代与对象可核"),
        ("历届城市序列的统计口径", 5, 4, 4, 4, 4, "以口径立题"),
        ("议题统计的口径基础", 4, 3, 4, 3, 4, "以基础立题"),
        ("城市年表的编制", 4, 5, 4, 4, 4, "以年表立题"),
        ("口径不一致的处置", 4, 3, 4, 3, 4, "以处置立题"),
    ]),
    ("V67.3.3.2", [
        ("本地委员会承办与基金会连续支持", 5, 4, 4, 4, 4, "两方职责明确"),
        ("组织委员会的地方轮替", 5, 4, 4, 4, 3, "以轮替立题"),
        ("跨届连续支持的机制", 5, 4, 4, 4, 3, "以机制立题"),
        ("历届委员会名单", 4, 5, 4, 4, 3, "以名单立题"),
        ("承办权的确定方式", 4, 4, 4, 4, 4, "以方式立题"),
    ]),
    ("V67.3.3.3", [
        ("2010 年设立的基金会", 5, 5, 4, 4, 4, "年份与机构可核"),
        ("基金会作为常设机构", 5, 4, 4, 4, 4, "以常设立题"),
        ("会议连续性的机构承接", 5, 4, 4, 4, 4, "以承接立题"),
        ("基金会的章程与职责", 4, 5, 4, 4, 4, "以职责立题"),
        ("设立前后的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.3.3.4", [
        ("2020 停办与 2021 转线上的断点", 5, 5, 5, 4, 4, "年份与形态可核"),
        ("停办一届与转线上的断点", 5, 4, 4, 4, 4, "以断点立题"),
        ("序列的形态变化", 5, 4, 4, 4, 4, "以形态立题"),
        ("两届的公告文本", 4, 5, 4, 4, 4, "以文本立题"),
        ("线上形式的得失", 4, 3, 4, 3, 4, "以得失立题"),
    ]),
    ("V67.3.3.5", [
        ("只能给出可得区间的参会规模", 5, 5, 4, 4, 4, "区间判断明确"),
        ("参会规模的可得区间", 5, 4, 4, 4, 4, "以区间立题"),
        ("早期记录稀疏的限度", 5, 4, 4, 4, 4, "以限度立题"),
        ("规模数据的来源", 4, 5, 4, 4, 4, "以来源立题"),
        ("区间估计的方法", 4, 4, 4, 4, 4, "以方法立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/3/%'"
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
    with open(f"{BASE}/V67-ch3c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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