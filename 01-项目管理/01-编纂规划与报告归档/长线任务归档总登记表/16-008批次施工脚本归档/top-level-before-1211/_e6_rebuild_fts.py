# -*- coding: utf-8 -*-
"""E6 重建 linux_mail_core FTS 为四列（补 body）。

流程：DROP SCHEMA fts_main_messages CASCADE → PRAGMA create_fts_index 四列。
硬超时 90 分钟（看门狗调用 con.interrupt）；失败则回退重建三列并复核。
"""
import duckdb
import os
import sys
import time
import threading

DB = r"D:\librebsd\03-原始史料库\11-邮件列表史料\05-linux-kernel\linux_mail_core.duckdb"
TMPDIR = r"D:\librebsd\script\_e6_lfts_tmp"
HARD_TIMEOUT_S = 90 * 60

os.makedirs(TMPDIR, exist_ok=True)

size_before = os.path.getsize(DB)
print(f"[before] db_bytes={size_before}", flush=True)


def create_index(cols, label):
    con = duckdb.connect(DB, read_only=False)
    con.execute("SET memory_limit='8GB'")
    con.execute("SET threads=4")
    # TMPDIR 为固定常量，直接内联字面量，避免 SQL 文本动态拼接
    con.execute("SET temp_directory='D:/librebsd/script/_e6_lfts_tmp'")
    # 清掉可能存在的半成品 schema
    try:
        con.execute("DROP SCHEMA IF EXISTS fts_main_messages CASCADE")
    except Exception as e:
        print(f"[{label}] pre-drop warn: {e}", flush=True)

    timed_out = {"hit": False}

    def watchdog():
        time.sleep(HARD_TIMEOUT_S)
        timed_out["hit"] = True
        try:
            con.interrupt()
        except Exception as e:
            print(f"[{label}] interrupt err: {e}", flush=True)

    wd = threading.Thread(target=watchdog, daemon=True)
    t0 = time.perf_counter()
    wd.start()
    try:
        con.execute(
            "PRAGMA create_fts_index('messages','id',"
            + ",".join(f"'{c}'" for c in cols)
            + ", stemmer='porter', stopwords='english', overwrite=1)"
        )
        ok = True
        err = None
    except Exception as e:
        ok = False
        err = f"{type(e).__name__}: {e}"
    elapsed = time.perf_counter() - t0
    timed_out_flag = timed_out["hit"]
    con.close()
    print(f"[{label}] ok={ok} elapsed_s={elapsed:.1f} timeout_hit={timed_out_flag} err={err}", flush=True)
    return ok, elapsed, err, timed_out_flag


# ---- 主路径：四列 ----
ok4, el4, err4, to4 = create_index(
    ["subject", "body", "from_name", "from_email"], "fts4"
)

result = None
if ok4:
    result = ("4col", el4, err4, to4)
else:
    print("[fts4] FAILED -> 回退三列重建", flush=True)
    ok3, el3, err3, to3 = create_index(
        ["subject", "from_name", "from_email"], "fts3"
    )
    result = ("3col", el3, err3, to3)
    if not ok3:
        result = ("FAILED_ALL", el3, err3, to3)

# ---- 验证 ----
con = duckdb.connect(DB, read_only=True)


def one(sql):
    return con.execute(sql).fetchone()[0]


print("\n== verify ==", flush=True)
print("messages_rows:", one("SELECT count(*) FROM messages"), flush=True)
try:
    nfields = one("SELECT count(*) FROM fts_main_messages.fields")
    print("fts_fields:", nfields, flush=True)
    for r in con.execute("SELECT * FROM fts_main_messages.fields ORDER BY 1").fetchall():
        print("  field:", r, flush=True)
except Exception as e:
    print("fields ERR:", e, flush=True)

for t in ["docs", "terms", "dict"]:
    try:
        print(f"{t}:", one(f"SELECT count(*) FROM fts_main_messages.{t}"), flush=True)
    except Exception as e:
        print(f"{t} ERR:", e, flush=True)


def sample(label, term):
    try:
        n = one(
            f"SELECT count(*) FROM messages "
            f"WHERE fts_main_messages.match_bm25(id,'{term}') IS NOT NULL"
        )
        print(f"sample {label} ({term}): {n}", flush=True)
    except Exception as e:
        print(f"sample {label} ERR: {e}", flush=True)


sample("subject", "subject:scheduler")
sample("body", "body:spinlock")
sample("from_email", "from_email:torvalds")

# body 字段限定真实性：命中 body:spinlock 但 subject 不含 spinlock 的行数应 > 0
try:
    n = one(
        "SELECT count(*) FROM messages WHERE "
        "fts_main_messages.match_bm25(id,'body:spinlock') IS NOT NULL "
        "AND (subject IS NULL OR subject NOT ILIKE '%spinlock%')"
    )
    print("body_qualified_only(spinlock, subject lacks):", n, flush=True)
except Exception as e:
    print("body_qualified_only ERR:", e, flush=True)

print("\n== constraints ==", flush=True)
for r in con.execute(
    "SELECT constraint_type, count(*) FROM duckdb_constraints() "
    "WHERE table_name='messages' GROUP BY constraint_type ORDER BY 1"
).fetchall():
    print("  ", r, flush=True)

con.close()

size_after = os.path.getsize(DB)
print(f"\n[after] db_bytes={size_after} delta={size_after - size_before}", flush=True)
print(f"RESULT mode={result[0]} elapsed_s={result[1]:.1f} timeout_hit={result[3]}", flush=True)
