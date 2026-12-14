"""E-3 收尾：lists.active 转 BOOLEAN（依赖 FK 需先重建 messages）。

DuckDB 不允许 ALTER 被 FK 引用的 lists，故按：暂存 messages 数据（无约束）
→ DROP messages → 重建 lists(BOOLEAN) → 重建 messages(含 FK) → 回灌 → FTS 重建。
用法：python e3_bool.py [--db <name>] [--apply]
"""
from __future__ import annotations

import argparse
import pathlib
import time

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
DBS = {
    "openbsd_mail": MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb",
    "dragonfly_mail": MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb",
    "other-bsd_mail": MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb",
    "usenet_mail": MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb",
}

LISTS_DDL = """CREATE TABLE lists_new(
  list_id BIGINT PRIMARY KEY,
  project VARCHAR,
  list_name VARCHAR NOT NULL,
  list_address VARCHAR,
  category VARCHAR,
  active BOOLEAN,
  first_year BIGINT,
  last_year BIGINT,
  message_count BIGINT,
  source_type VARCHAR,
  archive_url VARCHAR,
  status VARCHAR,
  note VARCHAR
)"""
LISTS_COLS = "list_id, project, list_name, list_address, category, active::BOOLEAN, first_year, last_year, message_count, source_type, archive_url, status, note"

MSG_DDL = """CREATE TABLE messages(
  id BIGINT PRIMARY KEY,
  list_id BIGINT NOT NULL,
  message_id VARCHAR,
  in_reply_to VARCHAR,
  thread_refs VARCHAR,
  subject VARCHAR,
  from_name VARCHAR,
  from_email VARCHAR,
  to_text VARCHAR,
  cc_text VARCHAR,
  date TIMESTAMPTZ,
  "year" BIGINT,
  "month" BIGINT,
  body VARCHAR,
  body_html VARCHAR,
  raw_headers VARCHAR,
  source_file VARCHAR,
  source_offset BIGINT,
  archive_url VARCHAR,
  msg_hash VARCHAR,
  date_local TIMESTAMPTZ,
  quality_flag VARCHAR,
  UNIQUE(message_id, list_id),
  FOREIGN KEY (list_id) REFERENCES lists(list_id)
)"""
MSG_COLS = "id, list_id, message_id, in_reply_to, thread_refs, subject, from_name, from_email, to_text, cc_text, date, \"year\", \"month\", body, body_html, raw_headers, source_file, source_offset, archive_url, msg_hash, date_local, quality_flag"


def run(name: str, apply: bool) -> None:
    con = duckdb.connect(str(DBS[name]))
    n0 = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    print(f"[{name}] messages={n0}；计划：暂存→重建 lists(active BOOLEAN)→重建 messages(FK)→FTS")
    if not apply:
        con.close()
        return
    t0 = time.time()
    con.execute("BEGIN")
    con.execute("CREATE TABLE messages_src AS SELECT * FROM messages")
    con.execute("DROP TABLE messages")
    con.execute(LISTS_DDL)
    con.execute("INSERT INTO lists_new SELECT list_id, project, list_name, list_address, category, active::BOOLEAN, first_year, last_year, message_count, source_type, archive_url, status, note FROM lists")
    con.execute("DROP TABLE lists")
    con.execute("ALTER TABLE lists_new RENAME TO lists")
    con.execute(MSG_DDL)
    con.execute('INSERT INTO messages SELECT id, list_id, message_id, in_reply_to, thread_refs, subject, from_name, from_email, to_text, cc_text, date, "year", "month", body, body_html, raw_headers, source_file, source_offset, archive_url, msg_hash, date_local, quality_flag FROM messages_src')
    con.execute("DROP TABLE messages_src")
    con.execute("COMMIT")
    n1 = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    if n1 != n0:
        raise SystemExit(f"[{name}] 行数不守恒 {n0} -> {n1}")
    try:
        con.execute("PRAGMA drop_fts_index('messages')")
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] drop_fts_index 跳过：{str(e)[:60]}")
    con.execute(
        "PRAGMA create_fts_index('messages','id','subject','body','from_name','from_email',"
        " stemmer='porter', stopwords='english', overwrite=1)"
    )
    docs = con.execute("SELECT COUNT(*) FROM fts_main_messages.docs").fetchone()[0]
    at = con.execute("SELECT data_type FROM duckdb_columns() WHERE table_name='lists' AND column_name='active'").fetchone()[0]
    print(f"[{name}] 完成：messages={n1} FTS docs={docs} lists.active={at}（{time.time() - t0:.1f}s）")
    con.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", choices=sorted(DBS))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    for n in ([args.db] if args.db else sorted(DBS)):
        run(n, args.apply)


if __name__ == "__main__":
    main()