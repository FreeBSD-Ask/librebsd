#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_spec_pairing.py — 建议书—specs 四件套配对与三位编号门禁（第四十九件）

判据（N1—N7）：
  N1 编号连续：specs/ 下的 NNN 目录从 001 起连续，不跳号、不重号。
  N2 四件套齐备：每包须有 spec.md／plan.md／tasks.md／checklist.md，且非空。
  N3 建议书同号配对：NNN >= 007 的 spec.md frontmatter 须有 recommendation:，
     指向存在的建议书；建议书文件名须以同号 NNN- 开头，并回指 spec 包目录名。
  N4 frontmatter 必填：NNN >= 007 须有 title/version/status/owner/created/updated/
     recommendation；status 在枚举内；created/updated 为 YYYY-MM-DD。
  N5 索引双向覆盖：specs/README.md 的编号行与磁盘目录集合相等。
  N6 无游离目录：specs/ 根下除 README.md 外，目录名须匹配 NNN-slug。
  N7 建议书／任务书反向配对：01-项目管理/01-编纂规划与报告归档/ 下 NNN >= 007 的
     编号建议书或任务书须有同号 spec 包。

001—006 为历史豁免：允许无建议书、无 frontmatter；不追溯改写。
只读；不写库、不删文件、不新建根目录、不执行 git 命令。

用法：
  python audit_spec_pairing.py            # 默认 --check
  python audit_spec_pairing.py --selftest # 正负夹具自检
  python audit_spec_pairing.py --list     # 列出编号与四件套状态
  python audit_spec_pairing.py --root D:\\librebsd
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

SPEC_RE = re.compile(r"^(\d{3})-([a-z0-9][a-z0-9-]*)$")
REC_RE = re.compile(r"^(\d{3})-(.*(?:建议书|任务书).*)\.md$")
FOUR = ("spec.md", "plan.md", "tasks.md", "checklist.md")
LEGACY_MAX = 6
STATUS = {"draft", "approved", "in-progress", "closed", "retired"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
INDEX_ROW_RE = re.compile(r"(?m)^\|\s*(\d{3})\s*\|")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return ""


def frontmatter(text: str) -> dict:
    """解析简易 YAML frontmatter 的顶层标量；嵌套结构忽略。"""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end]
    out = {}
    for line in block.splitlines():
        if not line or line[0] in " \t#":
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            out[key] = value
    return out


def spec_dirs(root: Path) -> list:
    base = root / "specs"
    if not base.is_dir():
        return []
    return sorted(
        d for d in base.iterdir()
        if d.is_dir() and SPEC_RE.match(d.name)
    )


def index_numbers(root: Path) -> set:
    text = _read(root / "specs" / "README.md")
    return {int(m.group(1)) for m in INDEX_ROW_RE.finditer(text)}


def validate(root: Path) -> list:
    """返回 [(判据号, 说明)]；空列表即 PASS。"""
    problems = []
    base = root / "specs"
    if not base.is_dir():
        return [("N0", "specs/ 目录不存在")]
    if not (base / "README.md").is_file():
        problems.append(("N0", "specs/README.md 不存在"))
    dirs = spec_dirs(root)
    if not dirs:
        return problems + [("N1", "specs/ 下无 NNN-slug 目录")]
    nums = []
    for d in dirs:
        m = SPEC_RE.match(d.name)
        nums.append(int(m.group(1)))
    # N1 编号连续、不重号
    if len(set(nums)) != len(nums):
        problems.append(("N1", "编号重复：%s" % sorted(nums)))
    expected = list(range(1, len(nums) + 1))
    if sorted(nums) != expected:
        missing = sorted(set(expected) - set(nums))
        extra = sorted(set(nums) - set(expected))
        detail = []
        if missing:
            detail.append("缺号 %s" % "、".join("%03d" % n for n in missing))
        if extra:
            detail.append("越界 %s" % "、".join("%03d" % n for n in extra))
        problems.append(("N1", "编号不连续：" + "；".join(detail)))
    # 逐包
    for d in dirs:
        n = int(SPEC_RE.match(d.name).group(1))
        # N2 四件套
        missing = [f for f in FOUR if not (d / f).is_file()]
        empty = [f for f in FOUR if (d / f).is_file() and not _read(d / f).strip()]
        if missing:
            problems.append(("N2", "%s 缺 %s" % (d.name, "、".join(missing))))
        if empty:
            problems.append(("N2", "%s 的空文件：%s" % (d.name, "、".join(empty))))
        if n <= LEGACY_MAX:
            continue
        # N3 建议书同号配对
        fm = frontmatter(_read(d / "spec.md"))
        rec = fm.get("recommendation", "").strip()
        if not rec:
            problems.append(("N3", "%s 缺 recommendation: 字段" % d.name))
        else:
            rec_path = root / rec
            if not rec_path.is_file():
                problems.append(("N3", "%s recommendation 指向不存在：%s" % (d.name, rec)))
            elif not rec_path.name.startswith("%03d-" % n):
                problems.append(("N3", "%s recommendation 文件名非 %03d- 开头：%s" % (d.name, n, rec_path.name)))
            else:
                rec_text = _read(rec_path)
                if d.name not in rec_text and ("specs/" + d.name) not in rec_text:
                    problems.append(("N3", "%s 建议书未回指 spec 包目录名" % d.name))
        # N4 frontmatter 必填
        required = ("title", "version", "status", "owner", "created", "updated", "recommendation")
        for key in required:
            if not fm.get(key, "").strip():
                problems.append(("N4", "%s 缺 frontmatter 字段 %s" % (d.name, key)))
        status = fm.get("status", "").strip()
        if status and status not in STATUS:
            problems.append(("N4", "%s status=%s 不在枚举内" % (d.name, status)))
        for key in ("created", "updated"):
            value = fm.get(key, "").strip()
            if value and not DATE_RE.match(value):
                problems.append(("N4", "%s %s=%s 非 YYYY-MM-DD" % (d.name, key, value)))
    # N5 索引双向覆盖
    indexed = index_numbers(root)
    disk = set(nums)
    if indexed != disk:
        missing = sorted(disk - indexed)
        orphan = sorted(indexed - disk)
        detail = []
        if missing:
            detail.append("目录未入索引 %s" % "、".join("%03d" % n for n in missing))
        if orphan:
            detail.append("索引行无目录 %s" % "、".join("%03d" % n for n in orphan))
        problems.append(("N5", "；".join(detail)))
    # N6 无游离目录
    for d in base.iterdir():
        if not d.is_dir():
            continue
        if not SPEC_RE.match(d.name):
            problems.append(("N6", "游离目录：specs/%s" % d.name))
    # N7 建议书反向配对
    rec_dir = root / "01-项目管理" / "01-编纂规划与报告归档"
    if rec_dir.is_dir():
        for f in sorted(rec_dir.glob("*.md")):
            m = REC_RE.match(f.name)
            if not m:
                continue
            n = int(m.group(1))
            if n <= LEGACY_MAX:
                continue
            if not any(d.name.startswith("%03d-" % n) for d in dirs):
                problems.append(("N7", "建议书／任务书无同号 spec：%s" % f.name))
    return problems


def run_check(root: Path) -> int:
    problems = validate(root)
    if not problems:
        dirs = spec_dirs(root)
        print("[PASS] 第四十九件：specs/ 编号 001—%03d 连续，四件套齐，配对与索引一致" % len(dirs))
        return 0
    for code, detail in problems:
        print("[FAIL] %s %s" % (code, detail))
    print("[FAIL] 第四十九件：%d 项问题" % len(problems))
    return 1


def run_list(root: Path) -> int:
    dirs = spec_dirs(root)
    print("编号  slug  四件套  建议书")
    for d in dirs:
        n = int(SPEC_RE.match(d.name).group(1))
        four = "齐" if all((d / f).is_file() for f in FOUR) else "缺"
        fm = frontmatter(_read(d / "spec.md"))
        rec = fm.get("recommendation", "—")
        print("%03d  %s  %s  %s" % (n, d.name[4:], four, rec))
    return 0


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _make_pkg(root: Path, num: int, slug: str, rec_name: str | None, with_fm: bool = True) -> Path:
    d = root / "specs" / ("%03d-%s" % (num, slug))
    d.mkdir(parents=True)
    fm = ""
    if with_fm:
        fm = (
            "---\n"
            "title: 测试规格 %03d\n"
            "version: 1.0.0\n"
            "status: in-progress\n"
            "owner: ykla\n"
            "created: 2026-11-29\n"
            "updated: 2026-11-29\n" % num
        )
        if rec_name:
            fm += "recommendation: %s\n" % rec_name
        fm += "---\n"
    _write(d / "spec.md", fm + "# spec %03d\n" % num)
    _write(d / "plan.md", "# plan %03d\n" % num)
    _write(d / "tasks.md", "# tasks %03d\n\n- [ ] T001 test\n" % num)
    _write(d / "checklist.md", "# checklist %03d\n\n- [ ] Check 001 test\n" % num)
    return d


def _make_rec(root: Path, num: int, spec_slug: str) -> Path:
    p = root / "01-项目管理" / "01-编纂规划与报告归档" / ("%03d-测试建议书-20261129.md" % num)
    _write(p, "# %03d 测试建议书\n\n**配对规格**：`specs/%03d-%s/`\n" % (num, num, spec_slug))
    return p


def _write_index(root: Path, nums: list) -> None:
    rows = ["# specs 索引", "", "| 编号 | slug | 建议书 | 四件套 | 状态 | 备注 |",
            "| ---- | ---- | ------ | ------ | ---- | ---- |"]
    for n in nums:
        rows.append("| %03d | test | — | 齐 | in-progress | 夹具 |" % n)
    _write(root / "specs" / "README.md", "\n".join(rows) + "\n")


def _positive(tmp: Path) -> Path:
    for n in range(1, LEGACY_MAX + 1):
        _make_pkg(tmp, n, "legacy-%02d" % n, None, with_fm=False)
    _make_rec(tmp, 7, "new-seven")
    _make_pkg(tmp, 7, "new-seven", "01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md")
    _write_index(tmp, list(range(1, 8)))
    return tmp


def _codes(root: Path) -> set:
    return {code for code, _ in validate(root)}


def selftest() -> int:
    base = Path(tempfile.mkdtemp(prefix="spec_pairing_"))
    passed = 0
    total = 0

    def case(name: str, mutate, expect: str) -> None:
        nonlocal passed, total
        total += 1
        tmp = base / ("case%d" % total)
        tmp.mkdir()
        _positive(tmp)
        mutate(tmp)
        codes = _codes(tmp)
        if expect in codes:
            passed += 1
            print("[PASS] %s 命中 %s" % (name, expect))
        else:
            print("[FAIL] %s 期望 %s，实得 %s" % (name, expect, sorted(codes)))

    try:
        # 正向
        total += 1
        tmp = base / "positive"
        tmp.mkdir()
        _positive(tmp)
        if not validate(tmp):
            passed += 1
            print("[PASS] 正向夹具零问题")
        else:
            print("[FAIL] 正向夹具仍有问题：%s" % validate(tmp))

        # N2 缺 checklist
        case("缺 checklist", lambda r: (r / "specs/007-new-seven/checklist.md").unlink(), "N2")
        # N3 recommendation 指向他号
        def bad_rec(r):
            p = r / "specs/007-new-seven/spec.md"
            text = _read(p).replace(
                "recommendation: 01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md",
                "recommendation: 01-项目管理/01-编纂规划与报告归档/008-测试建议书-20261129.md",
            )
            _write(p, text)
        case("recommendation 他号", bad_rec, "N3")
        # N3 建议书未回指
        def no_backref(r):
            p = r / "01-项目管理/01-编纂规划与报告归档/007-测试建议书-20261129.md"
            _write(p, "# 007 测试建议书\n")
        case("建议书未回指", no_backref, "N3")
        # N4 缺 status
        def no_status(r):
            p = r / "specs/007-new-seven/spec.md"
            _write(p, _read(p).replace("status: in-progress\n", ""))
        case("缺 status", no_status, "N4")
        # N5 目录未入索引
        def unindexed(r):
            _make_rec(r, 8, "new-eight")
            _make_pkg(r, 8, "new-eight", "01-项目管理/01-编纂规划与报告归档/008-测试建议书-20261129.md")
        case("目录未入索引", unindexed, "N5")
        # N5 索引行无目录
        def orphan_row(r):
            _write_index(r, [1, 2, 3, 4, 5, 6, 7, 9])
        case("索引行无目录", orphan_row, "N5")
        # N1 缺号：007 改 008，索引同步
        def gap(r):
            (r / "specs/007-new-seven").rename(r / "specs/008-new-seven")
            _write_index(r, [1, 2, 3, 4, 5, 6, 8])
        case("编号缺号", gap, "N1")
        # N6 游离目录
        def stray(r):
            (r / "specs" / "notes").mkdir()
        case("游离目录", stray, "N6")
        # N7 建议书无同号 spec
        def rec_without_spec(r):
            _write(
                r / "01-项目管理" / "01-编纂规划与报告归档" / "008-测试建议书-20261129.md",
                "# 008 测试建议书\n",
            )
        case("建议书无同号 spec", rec_without_spec, "N7")
        # N7 任务书无同号 spec
        def tb_without_spec(r):
            _write(
                r / "01-项目管理" / "01-编纂规划与报告归档" / "008-测试任务书-20261129.md",
                "# 008 测试任务书\n",
            )
        case("任务书无同号 spec", tb_without_spec, "N7")
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print("[%s] selftest %d/%d" % ("PASS" if passed == total else "FAIL", passed, total))
    return 0 if passed == total else 1


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="建议书—specs 四件套配对与三位编号门禁（第四十九件）")
    parser.add_argument("--root", default=None, help="仓库根；默认由脚本位置上溯 3 层")
    parser.add_argument("--check", action="store_true", help="默认行为；显式指定亦兼容")
    parser.add_argument("--selftest", action="store_true", help="正负夹具自检")
    parser.add_argument("--list", action="store_true", help="列出编号与四件套状态")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    root = Path(args.root).resolve() if args.root else repo_root()
    if args.list:
        return run_list(root)
    return run_check(root)


if __name__ == "__main__":
    sys.exit(main())
