"""008-9 T317 标题五候选（V67 第 5 章 5.7，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5g"

DATA = [
    ("V67.5.7.1", [
        ("历届存档公开、议程与幻灯片可下载", 5, 4, 4, 4, 4, "范围判断明确"),
        ("存档全公开的实际范围", 5, 4, 4, 4, 3, "以范围立题"),
        ("议程与幻灯片两类可下载", 5, 4, 4, 4, 3, "两类并列"),
        ("存档页面清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("下载格式的说明", 4, 3, 4, 3, 4, "以说明立题"),
    ]),
    ("V67.5.7.2", [
        ("YouTube 录像与第三方平台依赖", 5, 5, 4, 4, 4, "载体与依赖明确"),
        ("录像免费与平台依赖", 5, 4, 4, 4, 4, "以依赖立题"),
        ("长期可��性风险", 4, 3, 4, 3, 4, "以风险立题"),
        ("录像清单与链接", 4, 5, 4, 4, 4, "以链接立题"),
        ("平台迁移的记录", 4, 4, 4, 4, 4, "以记录立题"),
    ]),
    ("V67.5.7.3", [
        ("非强制的幻灯片上传与材料缺口", 5, 4, 4, 4, 4, "两项判断明确"),
        ("幻灯片上传的非制度化", 5, 4, 4, 4, 3, "以非制度化立题"),
        ("部分场次无材料可查", 5, 4, 4, 4, 3, "以缺口立题"),
        ("上传流程的现状", 4, 4, 4, 4, 4, "以现状立题"),
        ("补齐材料的建议", 4, 3, 4, 3, 4, "以建议立题"),
    ]),
    ("V67.5.7.4", [
        ("演讲为主、论文体裁较少的会议", 5, 4, 4, 4, 4, "体裁判断明确"),
        ("论文与幻灯片的体裁差别", 5, 4, 4, 4, 3, "以体裁立题"),
        ("与学术会议的体裁对照", 5, 4, 4, 4, 3, "以对照立题"),
        ("两类材料的比例", 4, 4, 4, 4, 4, "以比例立题"),
        ("体裁选择的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.5.7.5", [
        ("开放获取政策页遍寻不见的检索结果", 5, 5, 4, 5, 4, "检索面与限度可核"),
        ("开放获取条文的检索结果", 5, 4, 4, 4, 4, "以检索立题"),
        ("archives.php 返回 404 的记录", 5, 5, 4, 4, 4, "以 404 立题"),
        ("否定性断言的自证范围", 5, 4, 4, 4, 4, "以自证立题"),
        ("检索页面清单", 4, 5, 4, 4, 4, "以清单立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/5/%'"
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
    with open(f"{BASE}/V67-ch5g.tsv", "w", encoding="utf-8", newline="\n") as fh:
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