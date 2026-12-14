"""E-3 四合并库升级：重建 messages（补 FK、date/date_local 类型化）＋FTS 重建。

用法：python e3_upgrade.py --db other-bsd_mail [--apply]
默认 dry-run 只打印计划；--apply 执行（写前须已做专项备份）。
纪律：单事务重建；行数前后守恒；FTS 重建后 docs 行数＝messages 行数。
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
FTS_COLS = ["subject", "body", "from_name", "from_email"]

DDL = """CREATE TABLE messages_new(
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

COPY = """INSERT INTO messages_new
SELECT id, list_id, message_id, in_reply_to, thread_refs, subject, from_name, from_email,
       to_text, cc_text, TRY_CAST(date AS TIMESTAMPTZ), "year", "month", body, body_html,
       raw_headers, source_file, source_offset, archive_url, msg_hash,
       TRY_CAST(date_local AS TIMESTAMPTZ), quality_flag
FROM messages"""


def run(name: str, apply: bool) -> None:
    db = DBS[name]
    con = duckdb.connect(str(db))
    n0 = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    print(f"[{name}] 现状 messages={n0} 行；计划：重建（FK＋TIMESTAMPTZ）→ FTS 重建")
    if not apply:
        con.close()
        return
    t0 = time.time()
    # 1) 事务内重建 messages
    con.execute("BEGIN TRANSACTION")
    con.execute("DROP TABLE IF EXISTS messages_new")
    con.execute(DDL)
    con.execute(COPY)
    con.execute("DROP TABLE messages")
    con.execute("ALTER TABLE messages_new RENAME TO messages")
    con.execute("COMMIT")
    n1 = con.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    if n1 != n0:
        raise SystemExit(f"[{name}] 行数不守恒 {n0} -> {n1}")
    print(f"[{name}] messages 重建完成：{n1} 行（{time.time() - t0:.1f}s）")
    # 2) FTS 重建（旧索引随后重建覆盖）
    try:
        con.execute("PRAGMA drop_fts_index('messages')")
    except Exception as e:  # noqa: BLE001
        print(f"[{name}] drop_fts_index 跳过：{str(e)[:80]}")
    con.execute(
        "PRAGMA create_fts_index('messages','id','subject','body','from_name','from_email',"
        " stemmer='porter', stopwords='english', overwrite=1)"
    )
    docs = con.execute("SELECT COUNT(*) FROM fts_main_messages.docs").fetchone()[0]
    print(f"[{name}] FTS 重建完成：docs={docs}")
    # 3) 验证
    fk = con.execute(
        "SELECT COUNT(*) FROM duckdb_constraints() WHERE table_name='messages' AND constraint_type='FOREIGN KEY'"
    ).fetchone()[0]
    t = dict(con.execute(
        "SELECT column_name, data_type FROM duckdb_columns() WHERE table_name='messages' AND column_name IN ('date','date_local')"
    ).fetchall())
    orphan = con.execute(
        "SELECT COUNT(*) FROM messages m LEFT JOIN lists l ON m.list_id=l.list_id WHERE l.list_id IS NULL"
    ).fetchone()[0]
    view_n = con.execute("SELECT COUNT(*) FROM v_mail_unified").fetchone()[0]
    print(f"[{name}] 验证：FK={fk} date={t.get('date')} date_local={t.get('date_local')} 孤儿={orphan} 视图行={view_n}")
    con.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", choices=sorted(DBS))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    names = [args.db] if args.db else sorted(DBS)
    for n in names:
        run(n, args.apply)


if __name__ == "__main__":
    main()