#!/usr/bin/env python3
"""008-4 T307 S4 通用：向宿主写 DOC_MINE 块（has_block 幂等＋原子写）。config: host,anchor,block[{file}]"""
import json
import os
import sys
import tempfile
from pathlib import Path


def main(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    host = Path(cfg["host"])
    text = host.read_text(encoding="utf-8")
    assert cfg["anchor"] not in text, "块已存在（has_block）"
    out = text.rstrip("\n") + "\n\n" + cfg["block"].rstrip("\n") + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(host.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        os.replace(tmp, host)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print("written", host.name, "bytes", len(out.encode("utf-8")))


if __name__ == "__main__":
    main(sys.argv[1])
