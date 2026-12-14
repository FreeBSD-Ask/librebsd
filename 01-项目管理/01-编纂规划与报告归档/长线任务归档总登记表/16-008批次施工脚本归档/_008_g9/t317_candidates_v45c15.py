"""008-9 T317 标题五候选（V45 第 15 章，9 小节×5 候选，V45 收尾）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C15"

DATA = [
    # 15.1 编译器与库
    ("V45.15.1.1", [
        ("属性标注驱动的编译期边界检查", 5, 5, 5, 4, 4, "机制与阶段明确"),
        ("边界检查的编译标注", 5, 4, 4, 4, 4, "以标注立题"),
        ("检查前移到编译期的收益", 5, 4, 4, 4, 4, "以收益立题"),
        ("属性名称与用法", 4, 5, 4, 4, 4, "以用法立题"),
        ("运行时检查的保留项", 4, 4, 4, 4, 4, "以保留项立题"),
    ]),
    ("V45.15.1.2", [
        ("以回移上游提交并入的修正", 5, 5, 4, 4, 4, "方式判断明确"),
        ("上游补丁的回收态度", 5, 4, 4, 4, 4, "以回收立题"),
        ("不另立分支的原则", 5, 4, 4, 4, 4, "以原则立题"),
        ("回移清单与版本", 4, 5, 4, 4, 4, "以清单立题"),
        ("与上游的关系记录", 4, 4, 4, 4, 4, "以记录立题"),
    ]),
    ("V45.15.1.3", [
        ("带范围检查的标准转换接口", 5, 5, 5, 4, 4, "对象与效果明确"),
        ("安全转换函数的标准位", 5, 4, 4, 4, 4, "以标准立题"),
        ("错误处理不靠自觉的设计", 5, 4, 4, 4, 4, "以设计立题"),
        ("接口名与语义", 4, 5, 4, 4, 4, "以语义立题"),
        ("与旧接口的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    # 15.2 语言工具
    ("V45.15.2.1", [
        ("包树内多版并存须显式指定", 5, 5, 4, 4, 4, "状态与要求明确"),
        ("解释器多版本的包内并存", 5, 4, 4, 4, 4, "以并存立题"),
        ("显式指定的安装方式", 5, 4, 4, 4, 4, "以指定立题"),
        ("版本清单与口味", 4, 5, 4, 4, 4, "以口味立题"),
        ("并存的管理规则", 4, 4, 4, 4, 4, "以规则立题"),
    ]),
    ("V45.15.2.2", [
        ("沿用旧实现并持续扩充的宏处理器", 5, 4, 4, 4, 4, "判断明确"),
        ("宏处理器的长期扩展", 5, 4, 4, 4, 3, "以扩展立题"),
        ("脚本工具链的早期延续", 5, 4, 4, 4, 3, "以延续立题"),
        ("扩充功能清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("兼容性的约束", 4, 3, 4, 3, 4, "以约束立题"),
    ]),
    ("V45.15.2.3", [
        ("2003 年同一作者补入的计算器与任意精度工具", 5, 5, 5, 5, 4, "年份、作者与两工具可核"),
        ("计算工具的补入经过", 5, 4, 4, 4, 4, "以经过立题"),
        ("任意精度工具的功能", 4, 4, 4, 4, 4, "以功能立题"),
        ("入树与发行的时点", 4, 4, 4, 4, 4, "以时点立题"),
        ("作者的其他贡献", 4, 3, 4, 3, 4, "以贡献立题"),
    ]),
    # 15.3 语言与标准
    ("V45.15.3.1", [
        ("以机器无关为长期取向的源码树", 5, 4, 4, 4, 4, "取向判断明确"),
        ("机器无关的源码取向", 5, 4, 4, 4, 3, "以取向立题"),
        ("语言选型服从移植成本", 5, 4, 4, 4, 3, "以服从立题"),
        ("语言分布的统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("移植成本的考量", 4, 3, 4, 3, 4, "以考量立题"),
    ]),
    ("V45.15.3.2", [
        ("只接受宽松许可的准入门槛", 5, 5, 5, 4, 4, "门槛判断明确"),
        ("外来代码的许可门槛", 5, 4, 4, 4, 4, "以门槛立题"),
        ("附加限制与保密协议的拒绝", 5, 4, 4, 4, 4, "以拒绝立题"),
        ("许可审查流程", 4, 4, 4, 4, 4, "以流程立题"),
        ("被拒案例的记录", 4, 3, 4, 3, 4, "以记录立题"),
    ]),
    ("V45.15.3.3", [
        ("按需实现而非全盘追随的标准范围", 5, 4, 4, 4, 4, "分寸判断明确"),
        ("标准跟进的范围分寸", 5, 4, 4, 4, 3, "以分寸立题"),
        ("既有实践所需的限度", 4, 3, 4, 3, 4, "以限度立题"),
        ("标准清单与实现状态", 4, 4, 4, 4, 4, "以清单立题"),
        ("追随与按需的取舍", 4, 4, 4, 4, 4, "以取舍立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/15/%'"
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
    with open(f"{BASE}/V45-ch15.tsv", "w", encoding="utf-8", newline="\n") as fh:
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