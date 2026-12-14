"""008-9 T317 标题五候选（V45 第 3 章 3.4—3.6，11 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C3b"

DATA = [
    # 3.4 unveil 接口
    ("V45.3.4.1", [
        ("创新清单登记的 unveil 接口与 5.9 时点", 5, 5, 5, 5, 4, "日期、作者与版本可核"),
        ("收窄接口的登记条目", 4, 4, 4, 3, 3, "现题，时点未点"),
        ("官方清单的登记格式", 5, 5, 4, 4, 4, "以格式立题"),
        ("接口进入 5.9 的记录", 5, 4, 4, 4, 4, "以版本立题"),
        ("登记与手册页的互证", 5, 4, 4, 4, 4, "以互证立题"),
    ]),
    ("V45.3.4.2", [
        ("被 unveil 取代而退场的跟踪式限制机制", 5, 5, 5, 4, 4, "两代机制与判断明确"),
        ("旧机制的退场理���", 4, 3, 4, 3, 3, "现题，机制未点"),
        ("两代机制不并存的判断", 5, 4, 4, 4, 4, "以并存立题"),
        ("退场机制的清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("新旧机制的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V45.3.4.3", [
        ("手册页与登记条互证的 5.9 首现", 5, 5, 5, 5, 4, "两源互证可核"),
        ("首次出现的版本标注", 4, 3, 4, 3, 3, "现题，互证未点"),
        ("手册页的版本标注体例", 5, 4, 4, 4, 4, "以体例立题"),
        ("首现版本的两源对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("版本标注的校订", 4, 3, 4, 3, 4, "以校订立题"),
    ]),
    # 3.5 pledge 语法
    ("V45.3.5.1", [
        ("空格分隔承诺串所含子系统集合", 5, 5, 5, 4, 4, "形式与内容明确"),
        ("承诺字符串的声明形式", 4, 3, 4, 3, 3, "现题，子系统未点"),
        ("将来所需子系统的声明", 5, 4, 4, 4, 4, "以子系统立题"),
        ("承诺串的语法说明", 4, 4, 4, 4, 4, "以语法立题"),
        ("声明与实际的对应", 4, 3, 4, 3, 4, "以对应立题"),
    ]),
    ("V45.3.5.2", [
        ("纯字符串参数、关键词空格分列", 5, 5, 5, 4, 4, "两项形式判断明确"),
        ("关键词表的排列形式", 4, 3, 4, 3, 3, "现题，字符串未点"),
        ("结构化参数之缺", 5, 4, 4, 4, 4, "以缺位立题"),
        ("关键词表的完整清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("参数风格的设计取舍", 4, 4, 4, 4, 4, "以取舍立题"),
    ]),
    ("V45.3.5.3", [
        ("空指针表示不改当前值的中性含义", 5, 5, 5, 4, 4, "语义与用途明确"),
        ("空值参数的中性含义", 4, 3, 4, 3, 3, "现题，用途未点"),
        ("只调整一侧设置的支持", 5, 4, 4, 4, 4, "以用途立题"),
        ("空值的两类用法", 5, 4, 4, 4, 4, "两类并列"),
        ("API 语义的文档化", 4, 4, 4, 4, 4, "以文档立题"),
    ]),
    # 3.6 pledge 执行
    ("V45.3.6.1", [
        ("只可收窄、不得重开的承诺纪律", 5, 5, 5, 4, 4, "方向与禁令明确"),
        ("只减不增的收缩纪律", 4, 3, 4, 3, 3, "现题，重开未点"),
        ("已撤销子系统的不可重开", 5, 4, 4, 4, 4, "以禁令立题"),
        ("收窄操作的记录", 4, 4, 4, 4, 4, "以记录立题"),
        ("纪律的实现约束", 4, 3, 4, 3, 4, "以约束立题"),
    ]),
    ("V45.3.6.2", [
        ("可执行映射默认禁止与承诺门控", 5, 5, 5, 4, 4, "默认与例外明确"),
        ("执行权限的承诺门控", 4, 3, 4, 3, 3, "现题，默认未点"),
        ("显式申请对应承诺方可放行", 5, 4, 4, 4, 4, "以申请立题"),
        ("可执行映射的清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("门控的实现位置", 4, 4, 4, 4, 4, "以实现立题"),
    ]),
    ("V45.3.6.3", [
        ("默认阻断、仅承诺类别可通行的 ioctl", 5, 5, 5, 5, 4, "默认与例外可核"),
        ("ioctl 的承诺通行集", 5, 4, 4, 4, 4, "以通行集立题"),
        ("承诺列举类别的例外", 5, 4, 4, 4, 4, "以例外立题"),
        ("通行类别的清单", 5, 5, 4, 4, 4, "以清单立题"),
        ("阻断后的兼容问题", 4, 3, 4, 3, 4, "以问题立题"),
    ]),
    ("V45.3.6.4", [
        ("首次调用即改动的标准行为", 5, 5, 5, 4, 4, "对象与示例明确"),
        ("POSIX 行为的首处改易", 5, 4, 4, 4, 4, "以改易立题"),
        ("时钟不可再改的示例", 5, 5, 4, 4, 4, "以示例立题"),
        ("改易行为清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("兼容性代价的评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/3/%'"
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
    with open(f"{BASE}/V45-ch3b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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