#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_rust_unsafe.py — Rust 禁止 unsafe 门禁（第五十件）

判据：
  U1 自有 .rs 出现 `unsafe` 关键字（unsafe {}／unsafe fn／unsafe impl／
     unsafe trait／unsafe extern 等）即 FAIL。
  U2 出现 `#[allow(unsafe_code)]` 或其变体即 FAIL（不得以放行属性规避）。
  U3 自有 crate 的 Cargo.toml 未设 `unsafe_code = "forbid"`：
     workspace 根须有 `[workspace.lints.rust] unsafe_code = "forbid"`；
     成员须 `[lints] workspace = true` 或各自 `[lints.rust] unsafe_code = "forbid"`。
     本仓库当前无 ADR-015 独立汇编模块；该唯一例外落地时应在门禁加显式白名单。
注释与字符串／字符／raw string 中的 “unsafe” 字样不计。

扫描面：tracked 与未跟踪但未被 .gitignore 排除的 `*.rs`；不扫 .git／
node_modules／target。无 Rust 源码时为零态 PASS（合法，但应打印零态）。

只读；不写库、不删文件、不新建根目录、不执行 git add。

用法：
  python audit_rust_unsafe.py            # 默认 --check
  python audit_rust_unsafe.py --selftest # 正负夹具自检
  python audit_rust_unsafe.py --list     # 列出扫描文件
  python audit_rust_unsafe.py --json     # 机器可读
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

UNSAFE_RE = re.compile(r"\bunsafe\b")
ALLOW_RE = re.compile(r"allow\s*\(\s*unsafe_code\s*\)")
CHAR_RE = re.compile(r"'(?:\\.|\\u\{[0-9a-fA-F]+\}|[^'\\])'", re.S)


def strip_rust(text: str) -> str:
    """剥掉 Rust 注释、字符串、字符字面量与 raw string；保留换行。"""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        # 行注释
        if c == "/" and nxt == "/":
            j = text.find("\n", i)
            if j < 0:
                break
            out.append("\n")
            i = j + 1
            continue
        # 块注释（Rust 可嵌套）
        if c == "/" and nxt == "*":
            depth = 1
            i += 2
            while i < n and depth:
                if text.startswith("/*", i):
                    depth += 1
                    i += 2
                elif text.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
            out.append(" ")
            continue
        # raw string：r"..."、r#"..."#、br#"..."#
        start = -1
        if c == "b" and nxt == "r":
            start = i + 2
        elif c == "r":
            start = i + 1
        if start > i:
            j = start
            hashes = 0
            while j < n and text[j] == "#":
                hashes += 1
                j += 1
            if j < n and text[j] == '"':
                j += 1
                closing = '"' + "#" * hashes
                k = text.find(closing, j)
                i = n if k < 0 else k + len(closing)
                out.append(" ")
                continue
        # 普通字符串与 byte string
        if c == '"' or (c == "b" and nxt == '"'):
            j = i + 1 if c == '"' else i + 2
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == '"':
                    j += 1
                    break
                j += 1
            i = j
            out.append(" ")
            continue
        # 字符字面量；lifetime 不匹配则原样保留
        if c == "'":
            m = CHAR_RE.match(text, i)
            if m:
                i = m.end()
                out.append(" ")
                continue
        out.append(c)
        i += 1
    return "".join(out)


def scan_text(text: str) -> list:
    """返回 [(line, kind, snippet)]；kind 为 U1／U2。"""
    stripped = strip_rust(text)
    hits = []
    for m in UNSAFE_RE.finditer(stripped):
        line = stripped.count("\n", 0, m.start()) + 1
        hits.append((line, "U1", "unsafe"))
    for m in ALLOW_RE.finditer(stripped):
        line = stripped.count("\n", 0, m.start()) + 1
        hits.append((line, "U2", "allow(unsafe_code)"))
    return hits


def scan_file(path: Path) -> list:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return [(0, "U0", "unreadable")]
    return scan_text(text)


def list_rust_files(root: Path) -> list:
    """tracked＋未跟踪非忽略 .rs；git 不可用时回退磁盘遍历。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
             "--exclude-standard", "--", "*.rs"],
            capture_output=True, check=False,
        )
        if out.returncode == 0:
            raw = out.stdout.decode("utf-8", errors="replace")
            files = [root / p for p in raw.split("\0") if p]
            return sorted({p for p in files if p.is_file()})
    except OSError:
        pass
    files = []
    for p in root.rglob("*.rs"):
        parts = set(p.parts)
        if ".git" in parts or "node_modules" in parts or "target" in parts:
            continue
        files.append(p)
    return sorted(set(files))


def cargo_tomls(root: Path) -> list:
    """tracked＋未跟踪非忽略 Cargo.toml；git 不可用时回退磁盘遍历（跳过临时区）。"""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
             "--exclude-standard", "--", "*Cargo.toml"],
            capture_output=True, check=False,
        )
        if out.returncode == 0:
            raw = out.stdout.decode("utf-8", errors="replace")
            files = [root / p for p in raw.split("\0") if p]
            return sorted({p for p in files if p.is_file()})
    except OSError:
        pass
    files = []
    for p in root.rglob("Cargo.toml"):
        parts = set(p.parts)
        if parts & {".git", "node_modules", "target", "script", "_tmp", "review_logs"}:
            continue
        files.append(p)
    return sorted(set(files))


def _under(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def check_cargo_lints(root: Path) -> list:
    """U3：自有 crate 必须 unsafe_code = forbid（workspace 或 crate 级）。"""
    problems = []
    tomls = cargo_tomls(root)
    if not tomls:
        return []
    data = {}
    for p in tomls:
        try:
            data[p] = tomllib.loads(p.read_text(encoding="utf-8-sig"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            problems.append((p, "U3", "Cargo.toml 不可解析：%s" % exc))
    workspace_roots = []
    for p, d in data.items():
        ws = d.get("workspace")
        if not isinstance(ws, dict):
            continue
        lint = ws.get("lints", {}).get("rust", {}).get("unsafe_code")
        if lint == "forbid":
            workspace_roots.append(p.parent.resolve())
        else:
            problems.append((p, "U3", "workspace 缺 [workspace.lints.rust] unsafe_code = \"forbid\""))
    for p, d in data.items():
        pkg = d.get("package")
        if not isinstance(pkg, dict):
            continue
        lints = d.get("lints")
        if isinstance(lints, dict) and lints.get("workspace") is True:
            if not any(_under(p.parent.resolve(), ws) for ws in workspace_roots):
                problems.append((p, "U3", "crate 继承 workspace lints，但 workspace 未设 forbid"))
        else:
            lint = None
            if isinstance(lints, dict):
                lint = lints.get("rust", {}).get("unsafe_code")
            if lint != "forbid":
                problems.append((p, "U3", "crate 缺 [lints.rust] unsafe_code = \"forbid\"，也未 [lints] workspace = true"))
    return problems


def run_check(root: Path, as_json: bool = False) -> int:
    files = list_rust_files(root)
    results = []
    total = 0
    for path in files:
        hits = scan_file(path)
        rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
        for line, kind, snippet in hits:
            total += 1
            results.append({"file": rel, "line": line, "kind": kind, "snippet": snippet})
    cargo = check_cargo_lints(root)
    for p, kind, msg in cargo:
        total += 1
        rel = p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)
        results.append({"file": rel, "line": 0, "kind": kind, "snippet": msg})
    if as_json:
        print(json.dumps({"root": str(root), "files": len(files),
                          "cargo_tomls": len(cargo_tomls(root)), "hits": results},
                         ensure_ascii=False, indent=2))
    elif total:
        for r in results:
            loc = "%s:%s" % (r["file"], r["line"]) if r["line"] else r["file"]
            print("[FAIL] %s %s %s" % (r["kind"], loc, r["snippet"]))
        print("[FAIL] 第五十件：%d 处 Rust unsafe／allow(unsafe_code)／Cargo lint 缺失" % total)
    else:
        print("[PASS] 第五十件：扫描 %d 个 .rs、%d 个 Cargo.toml；unsafe 0；allow(unsafe_code) 0；unsafe_code=forbid 全设"
              % (len(files), len(cargo_tomls(root))))
        if not files:
            print("       （零态：本仓库当前无自有 Rust 源码；新增源码即受本门禁约束）")
    return 0 if total == 0 else 1


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def selftest() -> int:
    base = Path(tempfile.mkdtemp(prefix="rust_unsafe_"))
    cases = [
        ("safe.rs", "fn main() { let x = 1; }\n", 0),
        ("unsafe_block.rs", "fn main() { unsafe { let _ = 1; } }\n", 1),
        ("unsafe_fn.rs", "unsafe fn f() {}\n", 1),
        ("unsafe_impl.rs", "struct X;\nunsafe impl Send for X {}\n", 1),
        ("unsafe_trait.rs", "unsafe trait T {}\n", 1),
        ("unsafe_extern.rs", "unsafe extern \"C\" { fn f(); }\n", 1),
        ("allow.rs", "#[allow(unsafe_code)]\nfn f() {}\n", 1),
        ("comment.rs", "// unsafe\n/* unsafe */\nfn f() {}\n", 0),
        ("string.rs", "fn f() { let s = \"unsafe\"; let r = r#\"unsafe\"#; }\n", 0),
        ("char.rs", "fn f() { let c = 'u'; }\n", 0),
    ]
    passed = 0
    try:
        for name, text, want in cases:
            p = base / name
            _write(p, text)
            got = len(scan_file(p))
            ok = (got > 0) == (want > 0)
            print("[%s] %s 期望%s，实得 %d 处" % ("PASS" if ok else "FAIL", name, "命中" if want else "零命中", got))
            passed += 1 if ok else 0
        # 目录级：零态与混合
        _write(base / "nested" / "bad.rs", "unsafe {}\n")
        files = list_rust_files(base)
        total = sum(len(scan_file(p)) for p in files)
        ok = total >= 1
        print("[%s] 目录扫描 命中 %d 处" % ("PASS" if ok else "FAIL", total))
        passed += 1 if ok else 0

        # U3 Cargo lint：workspace forbid＋成员继承／缺省／缺继承／不可解析
        def cargo_case(name, root_text, member_text, want_problem):
            d = base / ("cargo_" + name)
            _write(d / "Cargo.toml", root_text)
            _write(d / "crates/x/Cargo.toml", member_text)
            _write(d / "crates/x/src/lib.rs", "pub fn f() {}\n")
            got = len(check_cargo_lints(d))
            ok = (got > 0) == want_problem
            print("[%s] Cargo %s 期望%s，实得 %d 项" % ("PASS" if ok else "FAIL", name, "有 U3" if want_problem else "无 U3", got))
            return ok

        ws_ok = "[workspace]\nmembers = [\"crates/x\"]\n\n[workspace.lints.rust]\nunsafe_code = \"forbid\"\n"
        ws_missing = "[workspace]\nmembers = [\"crates/x\"]\n"
        member_ok = "[package]\nname = \"x\"\nversion = \"0.1.0\"\n\n[lints]\nworkspace = true\n"
        member_missing = "[package]\nname = \"x\"\nversion = \"0.1.0\"\n"
        for name, rt, mt, want in (
            ("workspace+inherit", ws_ok, member_ok, False),
            ("workspace-missing", ws_missing, member_ok, True),
            ("member-missing", ws_ok, member_missing, True),
            ("malformed", "[workspace\n", member_ok, True),
        ):
            passed += 1 if cargo_case(name, rt, mt, want) else 0
    finally:
        shutil.rmtree(base, ignore_errors=True)
    total_cases = len(cases) + 1 + 4
    print("[%s] selftest %d/%d" % ("PASS" if passed == total_cases else "FAIL", passed, total_cases))
    return 0 if passed == total_cases else 1


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Rust 禁止 unsafe 门禁（第五十件）")
    parser.add_argument("--root", default=None, help="仓库根；默认由脚本位置上溯 3 层")
    parser.add_argument("--check", action="store_true", help="默认行为；显式指定亦兼容")
    parser.add_argument("--selftest", action="store_true", help="正负夹具自检")
    parser.add_argument("--list", action="store_true", help="列出扫描的 .rs")
    parser.add_argument("--json", action="store_true", help="机器可读输出")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    root = Path(args.root).resolve() if args.root else repo_root()
    if args.list:
        for p in list_rust_files(root):
            print(p.relative_to(root).as_posix() if p.is_relative_to(root) else p)
        return 0
    return run_check(root, as_json=args.json)


if __name__ == "__main__":
    sys.exit(main())
