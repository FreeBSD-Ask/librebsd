"""008-9 T317 标题五候选（V67 第 2 章 2.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C2a"

DATA = [
    ("V67.2.1.1", [
        ("1998 年 FREENIX 轨道作为专题前身", 5, 5, 5, 5, 4, "年份、专名与判断可核"),
        ("FREENIX 轨道作为专题前身", 5, 4, 4, 4, 4, "以前身立题"),
        ("BSD 议题以轨道形式进入年会", 5, 4, 4, 4, 4, "以形式立题"),
        ("轨道与独立会议的先后", 4, 4, 4, 4, 4, "以先后立题"),
        ("轨道议程的构成", 4, 3, 4, 3, 4, "以构成立题"),
    ]),
    ("V67.2.1.2", [
        ("1999 年蒙特雷年会的 BSD 议程席位", 5, 5, 5, 5, 4, "年份、地点与人物可核"),
        ("蒙特雷年会的 BSD 议程席位", 5, 4, 4, 4, 4, "以席位立题"),
        ("由 BSD 项目成员主持的议程", 5, 4, 4, 4, 4, "以主持立题"),
        ("专题议程成形的时点", 5, 4, 4, 4, 4, "以时点立题"),
        ("议程议题清单", 4, 4, 4, 4, 4, "以清单立题"),
    ]),
    ("V67.2.1.3", [
        ("BSD 与通用 UNIX 论文的同册刊行", 5, 5, 4, 4, 4, "编排方式明确"),
        ("通用会议内的 BSD 论文编排", 5, 4, 4, 4, 4, "以编排立题"),
        ("未分册状态与专题依附", 5, 4, 4, 4, 4, "以依附立题"),
        ("论文分册的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("合册刊行的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.2.1.4", [
        ("轨道与独立会议的议程自主权落差", 5, 5, 4, 4, 4, "两项对照明确"),
        ("专题轨与独立会议的层级落差", 5, 4, 4, 4, 4, "以层级立题"),
        ("议程与审稿的自主权", 5, 4, 4, 4, 4, "以自主权立题"),
        ("两种形式的权限对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("层级差的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.2.1.5", [
        ("议程组织经验由轨道移入独立会议", 5, 5, 5, 4, 4, "迁移判断明确"),
        ("专题经验向独立会议迁移", 5, 4, 4, 4, 4, "以迁移立题"),
        ("审稿经验的积累与移用", 5, 4, 4, 4, 4, "以经验立题"),
        ("经验的清单与承接者", 4, 5, 4, 4, 4, "以清单立题"),
        ("迁移的时点", 4, 3, 4, 3, 4, "以时点立题"),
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
    with open(f"{BASE}/V67-ch2a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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