"""E-4 验收：linux_mail_core 全项校验（2026-12-02）。

只读项 + FTS 建索引（写 core 文件）。判据见 007-E 任务书 §4.4。
"""
from __future__ import annotations

import pathlib
import sys

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料" / "05-linux-kernel"
CORE = MAIL / "linux_mail_core.duckdb"
PARQUET = MAIL / "parquet"
SRC = MAIL / "db"
EXPECT_ROWS = 9_266_064
SRC_LIBS = [
    "ksummit-discuss", "ksummit", "linux-api", "linux-arch", "linux-cve-announce",
    "linux-fsdevel", "linux-kernel-announce", "linux-man", "linux-mm", "linux-scsi",
    "linux-smp", "lkml", "netdev", "rust-for-linux", "sparclinux", "systemd-devel",
    "tech-board-discuss",
]
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str) -> None:
    results.append((name, ok, detail))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def main() -> int:
    con = duckdb.connect(":memory:")
    con.execute("ATTACH ? AS c (READ_ONLY)", [str(CORE)])
    rows = con.execute("SELECT COUNT(*) FROM c.messages").fetchone()[0]
    check("行数守恒", rows == EXPECT_ROWS, f"{rows} / 期望 {EXPECT_ROWS}")
    pk_dup = con.execute("SELECT COUNT(*) - COUNT(DISTINCT id) FROM c.messages").fetchone()[0]
    pk_null = con.execute("SELECT COUNT(*) FROM c.messages WHERE id IS NULL").fetchone()[0]
    check("PK", pk_dup == 0 and pk_null == 0, f"重 {pk_dup}／空 {pk_null}")
    uniq = con.execute(
        "SELECT COUNT(*) FROM (SELECT message_id, list_id FROM c.messages GROUP BY 1,2 HAVING COUNT(*)>1)"
    ).fetchone()[0]
    check("UNIQUE(message_id,list_id)", uniq == 0, f"重复组 {uniq}")
    fk = con.execute(
        "SELECT COUNT(*) FROM c.messages m LEFT JOIN c.lists l ON m.list_id=l.list_id WHERE l.list_id IS NULL"
    ).fetchone()[0]
    check("FK(list_id)", fk == 0, f"孤儿 {fk}")
    lists_n, names_n = con.execute("SELECT COUNT(*), COUNT(DISTINCT list_name) FROM c.lists").fetchone()
    check("lists", lists_n == 17 and names_n == 17, f"行 {lists_n}／名 {names_n}")
    pq = con.execute("SELECT COUNT(*) FROM read_parquet(?, hive_partitioning=true)",
                     [str(PARQUET / "**" / "*.parquet")]).fetchone()[0]
    check("Parquet 回查", pq == EXPECT_ROWS, f"{pq} / 期望 {EXPECT_ROWS}")
    synthetic = con.execute("SELECT COUNT(*) FROM c.messages WHERE message_id LIKE 'sha256:%'").fetchone()[0]
    check("systemd 空串处置", synthetic == 74, f"合成 {synthetic} 行（期望 74）")
    types = dict(con.execute(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_name='messages'"
    ).fetchall())
    check("时间类型化", types.get("date") == "TIMESTAMP" and types.get("year") == "INTEGER"
          and types.get("month") == "INTEGER", f"date={types.get('date')} year={types.get('year')} month={types.get('month')}")
    # 逐 list_id 行数与源库对齐（源库只读）
    mapping = dict(con.execute("SELECT list_name, list_id FROM c.lists").fetchall())
    bad = 0
    for lib in SRC_LIBS:
        f = SRC / f"{lib}.duckdb"
        if not f.exists():
            check(f"源库存在 {lib}", False, "missing")
            bad += 1
            continue
        src = duckdb.connect(":memory:")
        src.execute("ATTACH ? AS s (READ_ONLY)", [str(f)])
        src_n = src.execute("SELECT COUNT(*) FROM s.messages").fetchone()[0]
        src.close()
        lid = mapping.get(lib)
        core_n = con.execute("SELECT COUNT(*) FROM c.messages WHERE list_id=?", [lid]).fetchone()[0] if lid else -1
        if src_n != core_n:
            bad += 1
            print(f"    [FAIL] {lib}: 源 {src_n} vs core {core_n} (list_id={lid})")
    check("逐库行数对齐", bad == 0, f"不一致 {bad} 库")
    con.execute("DETACH c")

    # FTS（写 core）
    w = duckdb.connect(str(CORE))
    w.execute(
        "PRAGMA create_fts_index('messages','id','subject','body','from_name','from_email',"
        " stemmer='porter', stopwords='english', overwrite=1)"
    )
    n_subject = w.execute("SELECT COUNT(*) FROM fts_main_messages.match_bm25(id, 'kernel') WHERE score IS NOT NULL").fetchone()[0]
    n_body = w.execute("SELECT COUNT(*) FROM fts_main_messages.match_bm25(id, 'scheduler') WHERE score IS NOT NULL").fetchone()[0]
    n_from = w.execute("SELECT COUNT(*) FROM fts_main_messages.match_bm25(id, 'Linus') WHERE score IS NOT NULL").fetchone()[0]
    w.close()
    check("FTS 样例", n_subject > 0 and n_body > 0 and n_from > 0,
          f"kernel {n_subject}／scheduler {n_body}／Linus {n_from}")

    fails = [r for r in results if not r[1]]
    print(f"\n汇总：{len(results) - len(fails)}／{len(results)} PASS")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
