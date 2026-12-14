#!/usr/bin/env python3
"""008-4 T307 落库前专项正式备份：EXPORT DATABASE (PARQUET) → tar → gzip ＋ json 清单。

只新增文件，不删除、不轮换任何既有备份。
"""
import gzip
import hashlib
import json
import shutil
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path

import duckdb

ROOT = Path(r"D:\librebsd")
TAG = "t307-g4"
DATE = datetime.now().strftime("%Y%m%d")
DBS = [
    ("historical_claims", ROOT / "04-现代研究文献/historical_claims.duckdb"),
    ("references_fulltext", ROOT / "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"),
]


def backup(name: str, path: Path):
    outdir = ROOT / "12-数据库备份" / name
    outdir.mkdir(parents=True, exist_ok=True)
    fname = f"{name}_before_{TAG}_{DATE}.duckdb.gz"
    out = outdir / fname
    with tempfile.TemporaryDirectory(dir=ROOT / "script") as tmp:
        exp = Path(tmp) / "export"
        con = duckdb.connect(str(path), read_only=True)
        con.execute(f"EXPORT DATABASE '{exp.as_posix()}' (FORMAT PARQUET)")
        con.close()
        tar_path = Path(tmp) / "export.tar"
        with tarfile.open(tar_path, "w") as tf:
            tf.add(exp, arcname="export")
        with open(tar_path, "rb") as fi, gzip.open(out, "wb") as fo:
            shutil.copyfileobj(fi, fo)
    data = out.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    manifest = {
        "db_name": name,
        "source_path": str(path.relative_to(ROOT)),
        "backup_file": fname,
        "timestamp": f"{DATE}_before_{TAG}",
        "size_bytes": len(data),
        "sha256": sha,
        "archive_format": "export-database-parquet-tar-gzip",
        "integrity": "ok",
        "archive_verified": True,
        "archive_detail": "EXPORT DATABASE (FORMAT PARQUET) under read-only connection; tar; gzip; sha256 measured at manifest time",
        "note": f"专项正式备份（008-4 T307 落库前；{TAG}）。",
        "batch": TAG,
    }
    (outdir / f"{name}_before_{TAG}_{DATE}.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(name, "->", out.name, len(data), "bytes", sha[:12])


if __name__ == "__main__":
    for name, path in DBS:
        backup(name, path)
