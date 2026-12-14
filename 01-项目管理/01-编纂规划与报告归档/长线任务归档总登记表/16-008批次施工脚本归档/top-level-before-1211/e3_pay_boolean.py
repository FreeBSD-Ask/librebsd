"""E-3 技术债偿还：四库 lists.active 转 BOOLEAN（EXPORT/IMPORT 路径）。

DuckDB 2.0 在 ALTER TABLE ... RENAME 后 FK 反向依赖陈旧，ALTER COLUMN TYPE 被阻塞；
EXPORT DATABASE → 改 schema.sql 的 active BIGINT→BOOLEAN → IMPORT DATABASE 重建干净库，
0/1 自动转 BOOLEAN，FTS 表与视图随 parquet 恢复。
用法：python e3_pay_boolean.py <openbsd_mail|dragonfly_mail|usenet_mail>
"""
from __future__ import annotations

import datetime
import gzip
import hashlib
import io
import json
import os
import pathlib
import shutil

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
DBS = {
    "openbsd_mail": MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb",
    "dragonfly_mail": MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb",
    "usenet_mail": MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb",
}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def metrics(db: pathlib.Path) -> tuple:
    con = duckdb.connect(str(db), read_only=True)
    m = (
        con.execute("SELECT COUNT(*) FROM messages").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM (SELECT message_id, list_id FROM messages GROUP BY 1,2 HAVING COUNT(*)>1)").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM messages m LEFT JOIN lists l ON m.list_id=l.list_id WHERE l.list_id IS NULL").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM v_mail_unified").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM fts_main_messages.docs").fetchone()[0],
    )
    con.close()
    return m


def main() -> None:
    import sys
    name = sys.argv[1]
    src = DBS[name]
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    work = ROOT / "_tmp" / f"e3_pay_{name}"
    work.mkdir(parents=True, exist_ok=True)
    # 0) 偿还前备份
    outdir = ROOT / "12-数据库备份" / name
    outdir.mkdir(parents=True, exist_ok=True)
    gz = outdir / f"{ts}.db.gz"
    with open(src, "rb") as fi, gzip.open(gz, "wb", compresslevel=6) as fo:
        shutil.copyfileobj(fi, fo)
    (outdir / f"{ts}.json").write_text(
        json.dumps(
            {"db": name, "source": src.relative_to(ROOT).as_posix(), "source_bytes": src.stat().st_size,
             "source_sha256": sha256(src), "archive": gz.name, "archive_bytes": gz.stat().st_size,
             "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             "reason": "E-3 技术债偿还（active BOOLEAN）前专项备份"}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n")
    print(f"备份：{gz}（{gz.stat().st_size} B）")
    # 1) 旧库指标
    old = metrics(src)
    print("旧库指标（dup/orphan 不取，占位）:", old)
    # 2) EXPORT
    src_con = duckdb.connect(str(src), read_only=True)
    assert work.resolve().is_relative_to(ROOT.resolve()), "work 越出仓库根"
    # 切到工作目录后用固定字面量 '.'：不把动态路径拼进 SQL 文本
    prev_cwd = os.getcwd()
    os.chdir(work)
    try:
        src_con.execute("EXPORT DATABASE '.' (FORMAT PARQUET)")
    finally:
        os.chdir(prev_cwd)
    src_con.close()
    # 3) patch schema.sql
    sp = work / "schema.sql"
    s = io.open(sp, encoding="utf-8").read()
    old_ddl = "CREATE TABLE lists(list_id BIGINT, project VARCHAR, list_name VARCHAR, list_address VARCHAR, category VARCHAR, active BIGINT,"
    assert old_ddl in s, "lists 定义未找到"
    s = s.replace(old_ddl, "CREATE TABLE lists(list_id BIGINT, project VARCHAR, list_name VARCHAR, list_address VARCHAR, category VARCHAR, active BOOLEAN,", 1)
    io.open(sp, "w", encoding="utf-8", newline="\n").write(s)
    print("schema.sql patched")
    # 4) IMPORT 新库
    new = work / "new.duckdb"
    new_con = duckdb.connect(str(new))
    prev_cwd = os.getcwd()
    os.chdir(work)
    try:
        new_con.execute("IMPORT DATABASE '.'")
    finally:
        os.chdir(prev_cwd)
    new_con.close()
    # 5) 校验
    con = duckdb.connect(str(new), read_only=True)
    m = (
        con.execute("SELECT COUNT(*) FROM messages").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM (SELECT message_id, list_id FROM messages GROUP BY 1,2 HAVING COUNT(*)>1)").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM messages m LEFT JOIN lists l ON m.list_id=l.list_id WHERE l.list_id IS NULL").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM v_mail_unified").fetchone()[0],
        con.execute("SELECT COUNT(*) FROM fts_main_messages.docs").fetchone()[0],
    )
    at = con.execute("SELECT data_type FROM duckdb_columns() WHERE table_name='lists' AND column_name='active'").fetchone()[0]
    con.close()
    print("新库指标:", m, "| active:", at)
    if m != old:
        raise SystemExit(f"指标不一致：旧 {old} 新 {m}")
    if at != "BOOLEAN":
        raise SystemExit("active 未转 BOOLEAN")
    # 6) 替换
    shutil.move(str(new), str(src))
    shutil.rmtree(work, ignore_errors=True)
    print(f"[{name}] 偿还完成，已替换原库")


if __name__ == "__main__":
    main()