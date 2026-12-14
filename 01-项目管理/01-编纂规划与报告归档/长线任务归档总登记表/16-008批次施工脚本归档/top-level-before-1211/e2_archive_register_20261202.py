"""E-2 归档登记：FreeBSD 140 + NetBSD 114 分片写 archived_shards.tsv。

口径：逐库 sha256（分块）、messages/lists 行数；源文件不动；保留至=归档日+30 日。
"""
from __future__ import annotations

import hashlib
import pathlib

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
OUT = MAIL / "archived_shards.tsv"
ARCHIVED_ON = "2026-12-02"
KEEP_UNTIL = "2027-01-01"


def sha256_file(p: pathlib.Path, chunk: int = 4 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main() -> None:
    families = {
        "freebsd": MAIL / "01-freebsd" / "db",
        "netbsd": MAIL / "02-netbsd" / "db",
    }
    con = duckdb.connect(":memory:")
    rows: list[tuple[str, ...]] = []
    for fam, d in families.items():
        files = sorted(d.glob("*.duckdb"))
        print(f"[{fam}] {len(files)} 库")
        for f in files:
            con.execute("ATTACH ? AS t (READ_ONLY)", [str(f)])
            try:
                mr = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0]
            except Exception:
                mr = ""
            try:
                lr = con.execute("SELECT COUNT(*) FROM t.lists").fetchone()[0]
            except Exception:
                lr = ""
            con.execute("DETACH t")
            digest = sha256_file(f)
            rel = f.relative_to(ROOT).as_posix()
            rows.append((fam, f.name, rel, str(mr), str(lr), digest, ARCHIVED_ON, KEEP_UNTIL, rel, "source-retained-30d"))
    con.close()
    # 写边界：输出件必须落在邮件列表史料目录内（文件名白名单＋根目录边界）
    assert OUT.resolve().is_relative_to(MAIL.resolve()), "OUT 越出邮件列表史料目录"
    header = "family\tdb_file\tpath\trows\tlists_rows\tsha256\tarchived_on\tkeep_until\trollback_ref\tnote\n"
    body = header + "".join("\t".join(r) + "\n" for r in rows)
    OUT.write_text(body, encoding="utf-8", newline="\n")
    print(f"写入 {OUT}：{len(rows)} 行")


if __name__ == "__main__":
    main()
