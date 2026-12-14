"""008-9 T317 标题五候选（V45 第 2 章 2.4—2.6，9 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C2b"

DATA = [
    # 2.4 栈保护
    ("V45.2.4.1", [
        ("序言改写：金丝雀置于返回地址之前", 5, 5, 5, 5, 4, "机制与位置可核"),
        ("栈金丝雀的布置手法", 4, 3, 4, 3, 3, "现题，序言未点"),
        ("缓冲区紧邻金丝雀的布局", 5, 4, 4, 4, 4, "以布局立题"),
        ("函数序言的改写方式", 5, 4, 4, 4, 4, "以改写立题"),
        ("栈帧的示意与检测点", 4, 5, 4, 4, 4, "以检测立题"),
    ]),
    ("V45.2.4.2", [
        ("3.3：首个系统级默认启用栈保护的系统", 5, 5, 5, 4, 4, "版本与首创判断可核"),
        ("栈保护的系统级默认启用", 5, 4, 4, 4, 4, "以默认启用立题"),
        ("3.3 的系统范围默认", 4, 4, 4, 4, 4, "以版本立题"),
        ("首创主张的比较依据", 5, 4, 4, 4, 4, "以依据立题"),
        ("默认启用的平台差异", 4, 3, 4, 3, 4, "以差异立题"),
    ]),
    ("V45.2.4.3", [
        ("GCC 4 平台各共享库的独立 cookie", 5, 5, 5, 5, 4, "平台、对象与替换可核"),
        ("共享对象的独立金丝雀", 5, 4, 4, 4, 4, "以独立立题"),
        ("单一全局值到独立 cookie 的替换", 5, 5, 4, 4, 4, "以替换立题"),
        ("每库 cookie 的生成机制", 4, 4, 4, 4, 4, "以机制立题"),
        ("攻击面缩小的评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    # 2.5 分配器防护
    ("V45.2.5.1", [
        ("单一开发者提交的 malloc 随机化", 5, 5, 5, 4, 4, "主体与对象明确"),
        ("malloc 随机化的实现者", 4, 4, 4, 3, 3, "现题，提交未点"),
        ("分配器随机化的早期内存防护", 5, 4, 4, 4, 4, "以防护立题"),
        ("随机化算法的要点", 4, 4, 4, 4, 4, "以要点立题"),
        ("提交记录的核对", 4, 5, 4, 4, 4, "以记录立题"),
    ]),
    ("V45.2.5.2", [
        ("守护页与随机延迟释放的第二层防护", 5, 5, 5, 4, 4, "机制与层次明确"),
        ("guard page 与延迟释放", 5, 4, 4, 4, 4, "以机制立题"),
        ("另一开发者的补入", 4, 4, 4, 4, 4, "以主体立题"),
        ("两层防护的组合效果", 5, 4, 4, 4, 4, "以组合立题"),
        ("延迟释放的实现难点", 4, 4, 4, 4, 4, "以难点立题"),
    ]),
    ("V45.2.5.3", [
        ("4.4 版整体重写的分配器", 5, 5, 5, 4, 4, "版本与动作可核"),
        ("4.4 版的分配器再造", 3, 4, 4, 3, 3, "现题，整合未点"),
        ("前两代机制的整合", 5, 4, 4, 4, 4, "以整合立题"),
        ("重写的技术来源", 4, 4, 4, 4, 4, "以来源立题"),
        ("旧机制的去留", 4, 3, 4, 3, 4, "以去留立题"),
    ]),
    # 2.6 ASLR
    ("V45.2.6.1", [
        ("3.4：首个默认提供 ASLR 的广泛使用系统", 5, 5, 5, 4, 4, "版本与首创判断可核"),
        ("ASLR 的默认提供", 4, 4, 4, 3, 3, "现题，版本未点"),
        ("默认开启的机制说明", 5, 4, 4, 4, 4, "以说明立题"),
        ("首创主张的比较方法", 5, 4, 4, 4, 4, "以方法立题"),
        ("默认提供的平台范围", 4, 3, 4, 3, 4, "以范围立题"),
    ]),
    ("V45.2.6.2", [
        ("ld.so 随机顺序装载库的 ELF 平台", 5, 5, 5, 4, 4, "主体与效果明确"),
        ("库加载顺序的随机化", 5, 4, 4, 4, 4, "以随机化立题"),
        ("抵抗地址复用攻击的效果", 5, 4, 4, 4, 4, "以效果立题"),
        ("装载顺序的实现细节", 4, 4, 4, 4, 4, "以细节立题"),
        ("ELF 平台的适用范围", 4, 4, 4, 4, 4, "以范围立题"),
    ]),
    ("V45.2.6.3", [
        ("i386 平台库地址的随机映射", 5, 5, 5, 4, 4, "平台与对象可核"),
        ("i386 的地址随机映射", 3, 5, 4, 3, 3, "现题，多架构未点"),
        ("单一架构到多架构的覆盖扩展", 5, 4, 4, 4, 4, "以扩展立题"),
        ("架构覆盖清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("各架构的随机熵", 4, 4, 4, 4, 4, "以熵立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/2/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V45.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V45-ch2b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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