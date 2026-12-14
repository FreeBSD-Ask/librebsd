"""E-3 专项备份：四合并库 gzip 正式槽（2026-12-02）。

用法：python e3_backup.py [--db <openbsd_mail|dragonfly_mail|other-bsd_mail|usenet_mail>]
落点：12-数据库备份/<库名>/<YYYYMMDD_HHMMSS>.db.gz ＋同名 .json 清单。
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"
DBS = {
    "openbsd_mail": MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb",
    "dragonfly_mail": MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb",
    "other-bsd_mail": MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb",
    "usenet_mail": MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb",
}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def backup(name: str) -> pathlib.Path:
    src = DBS[name]
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    outdir = ROOT / "12-数据库备份" / name
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / f"{ts}.db.gz"
    with open(src, "rb") as fi, gzip.open(out, "wb", compresslevel=6) as fo:
        shutil.copyfileobj(fi, fo)
    meta = {
        "db": name,
        "source": str(src.relative_to(ROOT).as_posix()),
        "source_bytes": src.stat().st_size,
        "source_sha256": sha256(src),
        "archive": out.name,
        "archive_bytes": out.stat().st_size,
        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reason": "E-3 四合并库升级（FK／类型化／FTS）前专项备份",
    }
    (outdir / f"{ts}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8", newline="\n")
    print(f"{name}: {meta['source_bytes']} -> {meta['archive_bytes']} B  {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", choices=sorted(DBS))
    args = ap.parse_args()
    names = [args.db] if args.db else sorted(DBS)
    for n in names:
        backup(n)


if __name__ == "__main__":
    main()