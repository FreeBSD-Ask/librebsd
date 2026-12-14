# -*- coding: utf-8 -*-
"""批 41：把 AGENTS/流程规则中指向已删 8 个 .py 的操作性引用改为 dbtool 子命令。断言每处命中。"""
import io, sys

REPL = {
 "AGENTS.md": [
   ("`audit_task_spec_binding.py`（`--selftest` → 默认 `--check`）", "`dbtool audit-task-spec-binding`（`--selftest` → 默认 `--check`）"),
   ("`audit_rust_unsafe.py`（`--selftest` → `--check`）", "`dbtool audit-rust-unsafe`（`--selftest` → `--check`）"),
   ("`rotate_guard_state.py pre/post`", "`dbtool rotate-guard-state pre/post`"),
   ("`audit_title_term_forms.py` |", "`dbtool audit-title-term-forms` |"),
   ("`audit_markdown_lint.py` |", "`dbtool audit-markdown-lint` |"),
 ],
 "00-编纂规则与格式规范/01-规则/流程规则/06-门禁体系.md": [
   ("`python audit_markdown_lint.py`（跑闸面）", "`dbtool audit-markdown-lint`（跑闸面）"),
   ("| `audit_title_term_forms.py` |", "| `dbtool audit-title-term-forms` |"),
   ("| 第十件 | `audit_markdown_lint.py` |", "| 第十件 | `dbtool audit-markdown-lint` |"),
 ],
 "00-编纂规则与格式规范/01-规则/流程规则/01-复核与验证.md": [
   ("| G3 | `audit_markdown_lint.py`、", "| G3 | `dbtool audit-markdown-lint`、"),
 ],
 "00-编纂规则与格式规范/01-规则/流程规则/07-数据库与数据层.md": [
   ("python 00-编纂规则与格式规范/01-规则/脚本与命令/rotate_guard_state.py health", "dbtool rotate-guard-state health"),
   ("python 00-编纂规则与格式规范/01-规则/脚本与命令/rotate_guard_state.py pre", "dbtool rotate-guard-state pre"),
   ("python 00-编纂规则与格式规范/01-规则/脚本与命令/rotate_guard_state.py post", "dbtool rotate-guard-state post"),
 ],
}

bad = []
for p, pairs in REPL.items():
    s = io.open(p, "r", encoding="utf-8").read()
    for old, new in pairs:
        c = s.count(old)
        if c != 1:
            bad.append("%s :: count=%d :: %s" % (p, c, old[:50]))
        else:
            s = s.replace(old, new)
    if not any(b.startswith(p) for b in bad):
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("BAD:", len(bad))
for b in bad:
    print("  " + b)
sys.exit(1 if bad else 0)