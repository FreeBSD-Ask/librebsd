"""008-9 T317 标题五候选（V45 第 2 章 2.7—2.9，9 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C2c"

DATA = [
    # 2.7 地址空间随机化深化
    ("V45.2.7.1", [
        ("线程栈顶的随机间隙与 ROP 不确定性", 5, 5, 5, 4, 4, "位置与效果可核"),
        ("栈顶随机空隙的加入", 4, 3, 4, 3, 3, "现题，ROP 未点"),
        ("栈顶空隙对目标计算的扰动", 5, 4, 4, 4, 4, "以扰动立题"),
        ("空隙大小的分布", 4, 4, 4, 4, 4, "以分布立题"),
        ("ROP 目标的估算难度", 4, 4, 4, 4, 4, "以难度立题"),
    ]),
    ("V45.2.7.2", [
        ("每进程全新唯一地址空间的防护", 5, 4, 5, 4, 4, "对象与目的明确"),
        ("每进程地址空间的独立", 3, 3, 4, 3, 3, "现题，攻击类未点"),
        ("地址发现类攻击的防护面", 5, 4, 4, 4, 4, "以防护面立题"),
        ("地址空间隔离的实现", 4, 4, 4, 4, 4, "以实现立题"),
        ("随机化与隔离的配合", 4, 3, 4, 3, 4, "以配合立题"),
    ]),
    ("V45.2.7.3", [
        ("rc 启动时重链接 libc 的随机顺序", 5, 5, 5, 4, 4, "机制与效果可核"),
        ("启动时的库重链接", 5, 4, 4, 4, 4, "以重链接立题"),
        ("对象顺序每次随机的设计", 5, 4, 4, 4, 4, "以随机立题"),
        ("重链接的耗时代价", 4, 4, 4, 4, 4, "以代价立题"),
        ("rc 脚本的演进", 4, 3, 4, 3, 4, "以演进立题"),
    ]),
    # 2.8 ROP 缓解
    ("V45.2.8.1", [
        ("空操作改陷阱序列以压缩 ROP 工具", 5, 5, 5, 5, 4, "机制与效果可核"),
        ("trapsleds 的指令改写", 4, 5, 4, 4, 4, "以指令改写立题"),
        ("可用小工具的压缩", 5, 4, 4, 4, 4, "以压缩立题"),
        ("陷阱序列的构造", 4, 5, 4, 4, 4, "以构造立题"),
        ("压缩效果的度量", 4, 3, 4, 3, 4, "以度量立题"),
    ]),
    ("V45.2.8.2", [
        ("MAP_STACK 与栈指针的机会性核对", 5, 5, 5, 5, 4, "标志与机制可核"),
        ("MAP_STACK 的栈指针核对", 5, 4, 4, 4, 4, "以标志立题"),
        ("跨区跳转的拦截效果", 5, 4, 4, 4, 4, "以拦截立题"),
        ("内核检查的实现", 4, 4, 4, 4, 4, "以实现立题"),
        ("标志用法的推广", 4, 3, 4, 3, 4, "以推广立题"),
    ]),
    ("V45.2.8.3", [
        ("2016 年实现、6.0 默认开启的 SROP 缓解", 5, 5, 5, 5, 4, "年份、版本与机制可核"),
        ("SROP 缓解的启用年份", 4, 4, 4, 3, 3, "现题，默认开启未点"),
        ("信号返回导向编程的缓解", 5, 5, 4, 4, 4, "以机制立题"),
        ("默认开启的时点与配置", 5, 4, 4, 4, 4, "两项可核"),
        ("sigreturn 帧的加固", 4, 5, 4, 4, 4, "以帧立题"),
    ]),
    ("V45.2.8.4", [
        ("寄存器分配次序改写以减少多态返回", 5, 5, 5, 4, 4, "手段与目的明确"),
        ("寄存器分配顺序的调整", 4, 4, 4, 4, 4, "以调整立题"),
        ("多态返回指令的减少", 5, 4, 4, 4, 4, "以减少立题"),
        ("编译器改动的范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("收益的实测", 4, 3, 4, 3, 4, "以实测立题"),
    ]),
    # 2.9 RETGUARD
    ("V45.2.9.1", [
        ("逐函数随机 cookie 的 RETGUARD", 5, 5, 5, 4, 4, "机制与替换关系明确"),
        ("RETGUARD 的随机金丝雀", 5, 4, 4, 4, 4, "以金丝雀立题"),
        ("旧栈保护器的取替", 5, 4, 4, 4, 4, "以取替立题"),
        ("返回地址核对的流程", 4, 5, 4, 4, 4, "以流程立题"),
        ("cookie 来源的安全性", 4, 4, 4, 4, 4, "以安全性立题"),
    ]),
    ("V45.2.9.2", [
        ("6.4 在 amd64 与 arm64 的首装", 5, 5, 5, 5, 4, "版本与两架构可核"),
        ("两架构的首次投放", 5, 4, 4, 4, 4, "以投放立题"),
        ("函数返回入口的防护对象", 5, 4, 4, 4, 4, "以入口立题"),
        ("首装的实测结果", 4, 4, 4, 4, 4, "以实测立题"),
        ("两架构的差异", 4, 4, 4, 4, 4, "以差异立题"),
    ]),
    ("V45.2.9.3", [
        ("6.7 与 6.9 补入 mips64 与 powerpc 族", 5, 5, 5, 5, 4, "版本与两类架构可核"),
        ("mips64 与 powerpc 的后续", 5, 4, 4, 4, 4, "以后续立题"),
        ("按架构分批推广的过程", 5, 4, 4, 4, 4, "以分批立题"),
        ("各架构的落地年表", 4, 4, 4, 4, 4, "以年表立题"),
        ("剩余架构的待办", 4, 3, 4, 3, 4, "以待办立题"),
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
    with open(f"{BASE}/V45-ch2c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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