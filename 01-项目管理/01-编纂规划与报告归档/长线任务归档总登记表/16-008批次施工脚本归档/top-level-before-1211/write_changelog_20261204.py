# -*- coding: utf-8 -*-
"""一次性：为 2026-12-04 本会话已提交的三笔 007-E 批次写 changelog.duckdb。
单条短事务 + 遇锁退避重试（changelog 并发写纪律）。可重跑（先按 summary 去重）。
"""
import time
import duckdb
from datetime import datetime

DB = "01-项目管理/00-变更记录/changelog.duckdb"
DATE = "2026-12-04"

ENTRIES = [
    ("007-E-6B 解阻塞：TomlError 补 derive(Debug)（cargo test 编译修复）",
     "audit_rust_unsafe.rs 的 TomlError 缺 #[derive(Debug)]，致 cargo test "
     "编译失败（E0277，仅 test profile）。加 derive 修复；cargo test -p dbtool "
     "135 passed 0 failed。commit 23163a74d。为 007-E 全 Rust 线解阻塞。"),
    ("007-E-6B 修：audit_engineering_practice E5 改读 gate_registry.rs",
     "audit_gate_registry.py 于 E6B-29 已 Rust 化为 gate_registry.rs，但第二十九件 "
     "Python 版 E5 自检仍硬读已删除文件致恒 FAIL。改指 rust/crates/dbtool/src/"
     "gate_registry.rs（其 line 301/713 已含该条目），docstring 与失败文案同步；"
     "复跑 12 项 0 FAIL。commit 7a0351eb2。"),
    ("007-E-6A 批 9：cargo-deny/audit 工具链实跑 + deny.toml PASS + ADR-0028",
     "装 cargo-deny 0.22.2、cargo-audit 0.23.0。deny.toml：licenses allow 收敛为实测"
     "五类、advisories 两条带 reason+expiry 豁免（chrono RUSTSEC-2026-0543；"
     "pin-project-lite@0.2.18 yanked）、bans wildcards 暂降 warn。cargo deny check 实测 "
     "exit 0 四节全 ok。cargo-audit 拉 RustSec git 库 BLOCKED-NETWORK（已联网交叉核实，"
     "不在 CI 外虚报，ADR §12 记）。SBOM CI 五步接线核查齐备。ADR-0028（156 行）落地"
     " §6.6.6 决策并登记 02 工程决策索引。commit 14a060107。"),
]


def already(con, summary):
    return con.execute(
        "SELECT count(*) FROM entries WHERE date = ? AND summary = ?", [DATE, summary]
    ).fetchone()[0] > 0


def main():
    con = duckdb.connect(DB)
    for summary, content in ENTRIES:
        if already(con, summary):
            print("SKIP (已存在):", summary[:40])
            continue
        last_err = None
        for attempt in range(8):
            try:
                next_id = con.execute("SELECT max(id)+1 FROM entries").fetchone()[0]
                order = con.execute(
                    "SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date = ?",
                    [DATE],
                ).fetchone()[0]
                con.execute(
                    "INSERT INTO entries (id, date, entry_order, summary, content, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    [next_id, DATE, order, summary, content,
                     datetime.now().isoformat(timespec="seconds")],
                )
                con.commit()
                print("OK id=%d order=%d: %s" % (next_id, order, summary[:40]))
                last_err = None
                break
            except Exception as e:  # 锁占用 → 退避重试
                last_err = e
                print("retry %d: %s" % (attempt + 1, str(e)[:80]))
                time.sleep(15)
        if last_err is not None:
            print("FAIL: %s" % summary[:40])
    con.close()


if __name__ == "__main__":
    main()
