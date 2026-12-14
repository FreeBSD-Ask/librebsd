# -*- coding: utf-8 -*-
"""007-E-6B 批 41 机械替换器：8 件已 wired 门禁 Python→Rust 退役的规则化部分。
仅改 gate_registry.rs（script/STAGE_MAP）与 脚本与命令/README.md 行；不删 .py、不改 GATES。
每处替换断言数量；不符即报错退出（不写盘）。
"""
import io, sys, re

REG = "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/gate_registry.rs"
README = "00-编纂规则与格式规范/01-规则/脚本与命令/README.md"

# (py, subcmd, rs, stage)
MAPS = [
    ("audit_markdown_lint.py", "audit-markdown-lint", "audit_markdown_lint.rs", "G3"),
    ("audit_rust_unsafe.py", "audit-rust-unsafe", "audit_rust_unsafe.rs", "G3,G4"),
    ("audit_title_term_forms.py", "audit-title-term-forms", "audit_title_term_forms.rs", "G3,G4"),
    ("guard_source_chars.py", "guard-source-chars", "guard_source_chars.rs", "G3"),
    ("premerge_keyguard.py", "premerge-keyguard", "premerge_keyguard.rs", None),  # 不在 registry
    ("rotate_guard_state.py", "rotate-guard-state", "rotate_guard_state.rs", "G3"),
    ("audit_task_spec_binding.py", "audit-task-spec-binding", "audit_task_spec_binding.rs", "G3,G4"),
    ("audit_temp_residue.py", "audit-temp-residue", "audit_temp_residue.rs", "G3,G4"),
]

def read(p):
    with io.open(p, "r", encoding="utf-8") as f:
        return f.read()

def write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

def main():
    reg = read(REG); rd = read(README)
    errs = []
    script_hits = 0; stage_hits = 0; readme_hits = 0
    for py, sub, rs, stage in MAPS:
        # registry script 行
        old = 'script: "00-编纂规则与格式规范/01-规则/脚本与命令/' + py + '"'
        new = 'script: "00-编纂规则与格式规范/01-规则/脚本与命令/rust/crates/dbtool/src/' + rs + '"'
        c = reg.count(old)
        if c == 1:
            reg = reg.replace(old, new); script_hits += 1
        elif c == 0 and stage is None:
            pass  # premerge 预期不在
        else:
            errs.append("script count=%d for %s" % (c, py))
        # STAGE_MAP
        if stage is not None:
            olds = '("%s", "%s")' % (py, stage)
            news = '("%s", "%s")' % (rs, stage)
            c = reg.count(olds)
            if c == 1:
                reg = reg.replace(olds, news); stage_hits += 1
            else:
                errs.append("stage count=%d for %s" % (c, py))
        # README 行
        oldr = "| [%s](%s) | **" % (py, py)
        newr = ("| ~~%s~~ | **已退役（2026-12-05）**：Rust 化为 `dbtool %s`"
                "（`rust/crates/dbtool/src/%s`）；**" % (py, sub, rs))
        c = rd.count(oldr)
        if c == 1:
            rd = rd.replace(oldr, newr); readme_hits += 1
        else:
            errs.append("readme count=%d for %s" % (c, py))
    print("script_hits=%d stage_hits=%d readme_hits=%d" % (script_hits, stage_hits, readme_hits))
    if errs:
        print("ERRORS:")
        for e in errs: print("  " + e)
        sys.exit(1)
    write(REG, reg); write(README, rd)
    print("WROTE registry + README")

main()