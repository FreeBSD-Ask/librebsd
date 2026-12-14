#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""manual_cleanup_exact_paths.py — 2026-12-08 人工复核后的一次性精确路径清理。

目标（全部为可再生缓存/一次性残留，逐条来源见注释）：
  1. .mimosa/ 运行态缓存（Mimosa 插件 hook-state 与源码基线快照；.gitignore 注明“本机运行态”）；
  2. 05-卷册大纲/目录/vitepress/vNN/ 生成页（本地 .gitignore：“由 scripts/gen-pages.ts 产出，随构建再生”）；
  3. 一次性残留：debug.log、_watch_* 旧监视器（.ps1/log）、_db_row_mining 中间件、results.jsonl（run_gate_matrix 输出）。

安全红线：只用精确路径（vNN 先枚举再按 ^v\\d{2}$ 校验，不用通配删除）；拒绝已跟踪文件、
符号链接、仓库外路径与 12-数据库备份/ 下路径；删除前逐件写 path/size/sha256 清单。
默认 dry-run；--apply 才删除。本件为临时脚本（script/），不承担自动化。
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = ROOT / "script" / "_cleanup_20261208"

MIMOSA_DIRS = [
    ".mimosa",
    "00-编纂规则与格式规范/01-规则/脚本与命令/.mimosa",
    "00-编纂规则与格式规范/01-规则/脚本与命令/rust/.mimosa",
    "01-项目管理/01-编纂规划与报告归档/.mimosa",
    "03-原始史料库/11-邮件列表史料/05-linux-kernel/mining/01-战线spec/.mimosa",
    "03-原始史料库/11-邮件列表史料/05-linux-kernel/mining/03-候选/.mimosa",
    "04-现代研究文献/01-参考文献总目/99-考据新增/.mimosa",
    "05-卷册大纲/映射/.mimosa",
    "05-卷册大纲/目录/.mimosa",
    "08-核查报告与多轮复核/06-全书综合核查/大纲逐文件核查报告-2026-09-06/第13卷-bsd衍生操作系统/第258章-史观审视采访与媒体/.mimosa",
    "08-核查报告与多轮复核/重构2026/script/.mimosa",
    "specs/007-project-structure-standardization/.mimosa",
    "specs/007-project-structure-standardization/annex-008-axiomatic-proof/.mimosa",
    "specs/007-project-structure-standardization/annex-008-axiomatic-proof/formal/.lake/packages/mathlib/.mimosa",
    "specs/007-project-structure-standardization/annex-008-axiomatic-proof/formal/.mimosa",
    "specs/007-project-structure-standardization/annex-008-axiomatic-proof/formal/fixtures/.mimosa",
    "specs/008-claim-doubt-evidence-base/axiomatic/.mimosa",
    "specs/008-claim-doubt-evidence-base/axiomatic/lean/.mimosa",
    "_tmp/lean-work/.mimosa",
    "_tmp/pa_neg/.mimosa",
]

# dvd6/ 为外部资料快照，其内 .mimosa 不动（不属本项目工作区）。

SINGLE_FILES = [
    "debug.log",  # crashpad 报错日志（2026-11-12），*.log 全局忽略
    "00-编纂规则与格式规范/01-规则/_watch_git.ps1",  # 旧 PowerShell 监视器（项目已禁 .ps1）
    "00-编纂规则与格式规范/01-规则/_watch_last.log",  # 同上运行日志（2026-09-17 后未再写）
    "00-编纂规则与格式规范/01-规则/_watch_history.log",
    "00-编纂规则与格式规范/script/_db_row_mining/audit_outline/outline_scan_snapshot.json",
    "00-编纂规则与格式规范/script/_db_row_mining/audit_outline/_f4len6_verify.log",
    "00-编纂规则与格式规范/01-规则/脚本与命令/results.jsonl",  # run_gate_matrix.rs 的输出件
]

VITEPRESS = "05-卷册大纲/目录/vitepress"
VN_RE = re.compile(r"^v\d{2}$")


def load_tracked() -> set[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True
    ).stdout
    return {x for x in out.decode("utf-8", "surrogateescape").split("\0") if x}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files: list[Path] = []
    for dirpath, _dirnames, filenames in os.walk(target):
        for name in filenames:
            files.append(Path(dirpath) / name)
    return files


def unlink_retry(p: Path) -> None:
    for _ in range(6):
        try:
            p.unlink()
            return
        except PermissionError:
            try:
                os.chmod(p, 0o666)
            except OSError:
                pass
        except FileNotFoundError:
            return
    raise OSError(f"无法删除 {p}")


def rmdir_tree(target: Path) -> None:
    if target.is_file():
        return
    for dirpath, _dirnames, _filenames in os.walk(target, topdown=False):
        try:
            os.rmdir(dirpath)
        except OSError:
            pass


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    targets: list[Path] = []
    for rel in MIMOSA_DIRS + SINGLE_FILES:
        targets.append(ROOT / rel)
    vdir = ROOT / VITEPRESS
    if vdir.is_dir():
        for d in sorted(vdir.iterdir()):
            if d.is_dir() and VN_RE.match(d.name):
                targets.append(d)

    bad = 0
    rows = []
    tracked_set = load_tracked()
    for t in targets:
        rel = t.relative_to(ROOT).as_posix()
        if not str(t.resolve()).startswith(str(ROOT.resolve())):
            print(f"REFUSE 仓库外：{rel}")
            bad += 1
            continue
        if rel.startswith("12-数据库备份/") or "/12-数据库备份/" in rel:
            print(f"REFUSE 备份目录：{rel}")
            bad += 1
            continue
        if not t.exists():
            print(f"SKIP 未找到路径：{rel}")
            continue
        files = collect_files(t)
        n = len(files)
        nbytes = sum(f.stat().st_size for f in files)
        tracked = [f.relative_to(ROOT).as_posix() for f in files if f.relative_to(ROOT).as_posix() in tracked_set]
        if tracked:
            print(f"REFUSE 含已跟踪文件：{rel}（{len(tracked)} 件，示例 {tracked[0]}）")
            bad += 1
            continue
        links = [f for f in files if f.is_symlink()]
        if links:
            print(f"REFUSE 含符号链接：{rel}（{links[0]}）")
            bad += 1
            continue
        rows.append((t, rel, files, nbytes))
        print(f"{'APPLY' if args.apply else 'DRYRUN'}  {rel}  文件 {n} 件 / {nbytes:,} B")

    print(f"合计 {len(rows)} 个目标；拒绝 {bad}；总字节 {sum(r[3] for r in rows):,}")
    if not args.apply or bad:
        if bad:
            print("有拒绝项，未执行删除。")
        return 1 if bad else 0

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    manifest = LOG_DIR / "manual_delete_manifest.tsv"
    done = 0
    with manifest.open("w", encoding="utf-8", newline="") as fh:
        fh.write("path\tsize\tsha256\n")
        for t, rel, files, _nbytes in rows:
            for f in files:
                r = f.relative_to(ROOT).as_posix()
                fh.write(f"{r}\t{f.stat().st_size}\t{sha256(f)}\n")
            for f in files:
                unlink_retry(f)
            rmdir_tree(t)
            done += 1
            print(f"DONE {rel}")
    print(f"已删除 {done} 个目标；清单 {manifest.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
