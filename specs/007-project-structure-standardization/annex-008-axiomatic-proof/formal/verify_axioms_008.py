#!/usr/bin/env python3
"""P1 形式系统自检器：校验公理、定义、定理、追溯表与版本表。"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DOC = BASE / "公理化体系.md"
TRACE = BASE / "traceability.tsv"
VERSIONS = BASE / "versions.tsv"

EXPECTED_AXIOMS = {f"A{i:02d}" for i in range(1, 31)}
EXPECTED_DEFS = {f"D{i}" for i in range(1, 9)}
EXPECTED_THEOREMS = {f"T{i}" for i in range(1, 21)}
EXPECTED_GOALS = {f"G{i}" for i in range(1, 11)}
EXPECTED_FRS = {f"FR-{i:03d}" for i in range(1, 14)}
TRACE_COLS = ("goal", "description", "frs", "axioms", "theorems", "evidence", "status")
VERSION_COLS = ("tool", "version", "command", "exit_code", "status", "note")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_ids(text: str) -> tuple[list[str], list[str], list[str]]:
    rows = re.findall(r"^\|\s*([ADT])(\d{1,2})\b", text, re.MULTILINE)
    axioms = [f"{kind}{num}" for kind, num in rows if kind == "A"]
    defs = [f"{kind}{num}" for kind, num in rows if kind == "D"]
    theorems = [f"{kind}{num}" for kind, num in rows if kind == "T"]
    return axioms, defs, theorems


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def split_ids(value: str) -> set[str]:
    return {part.strip() for part in value.split(";") if part.strip()}


def validate(
    doc_text: str,
    trace_rows: list[dict[str, str]],
    version_rows: list[dict[str, str]],
) -> list[str]:
    errors: list[str] = []
    axioms, defs, theorems = parse_ids(doc_text)

    for label, ids, expected in (
        ("公理", axioms, EXPECTED_AXIOMS),
        ("定义", defs, EXPECTED_DEFS),
        ("定理", theorems, EXPECTED_THEOREMS),
    ):
        if len(ids) != len(set(ids)):
            errors.append(f"{label}编号重复")
        missing = sorted(expected - set(ids))
        extra = sorted(set(ids) - expected)
        if missing:
            errors.append(f"{label}缺号：{','.join(missing)}")
        if extra:
            errors.append(f"{label}越界：{','.join(extra)}")

    headers = set(trace_rows[0].keys()) if trace_rows else set()
    if headers != set(TRACE_COLS):
        errors.append(f"追溯表列不符：{sorted(headers)}")
    if len(trace_rows) != len(EXPECTED_GOALS):
        errors.append(f"追溯表行数 {len(trace_rows)}，应为 {len(EXPECTED_GOALS)}")

    goals: set[str] = set()
    fr_union: set[str] = set()
    axiom_union: set[str] = set()
    theorem_union: set[str] = set()

    for index, row in enumerate(trace_rows, start=2):
        for col in TRACE_COLS:
            if not (row.get(col) or "").strip():
                errors.append(f"追溯表第 {index} 行列 {col} 为空")
        goal = (row.get("goal") or "").strip()
        goals.add(goal)
        fr_union |= split_ids(row.get("frs") or "")
        axiom_union |= split_ids(row.get("axioms") or "")
        theorem_union |= split_ids(row.get("theorems") or "")

    missing_goals = sorted(EXPECTED_GOALS - goals)
    extra_goals = sorted(goals - EXPECTED_GOALS)
    if missing_goals:
        errors.append(f"目标缺号：{','.join(missing_goals)}")
    if extra_goals:
        errors.append(f"目标越界：{','.join(extra_goals)}")

    missing_frs = sorted(EXPECTED_FRS - fr_union)
    extra_frs = sorted(fr_union - EXPECTED_FRS)
    if missing_frs:
        errors.append(f"FR 缺号：{','.join(missing_frs)}")
    if extra_frs:
        errors.append(f"FR 越界：{','.join(extra_frs)}")

    if axiom_union != EXPECTED_AXIOMS:
        errors.append("追溯表未覆盖全部 A01—A30")
    if theorem_union != EXPECTED_THEOREMS:
        errors.append("追溯表未覆盖全部 T1—T20")

    if len(version_rows) != 7:
        errors.append(f"版本表行数 {len(version_rows)}，应为 7")
    if version_rows:
        headers = set(version_rows[0].keys())
        if headers != set(VERSION_COLS):
            errors.append(f"版本表列不符：{sorted(headers)}")
    for index, row in enumerate(version_rows, start=2):
        for col in VERSION_COLS:
            if not (row.get(col) or "").strip():
                errors.append(f"版本表第 {index} 行列 {col} 为空")
    return errors


def run_selftest(doc_text: str, trace_rows: list[dict[str, str]], version_rows: list[dict[str, str]]) -> int:
    baseline = validate(doc_text, trace_rows, version_rows)
    if baseline:
        print("基线不通过：")
        for error in baseline:
            print(f"  - {error}")
        return 1

    cases: list[tuple[str, list[str]]] = []

    cases.append(("缺公理", validate(doc_text.replace("| A30 |", "| A31 |"), trace_rows, version_rows)))
    cases.append(("重复公理", validate(doc_text + "\n| A01 | 重复 | 重复 |\n", trace_rows, version_rows)))
    cases.append(("缺定理", validate(doc_text.replace("| T20 |", "| T21 |"), trace_rows, version_rows)))
    cases.append(("缺目标", validate(doc_text, trace_rows[:-1], version_rows)))
    cases.append(("缺 FR", validate(doc_text, [{**row, "frs": row["frs"].replace("FR-013", "")} for row in trace_rows], version_rows)))
    cases.append(("缺追溯公理", validate(doc_text, [{**row, "axioms": row["axioms"].replace("A30", "")} for row in trace_rows], version_rows)))
    cases.append(("缺版本", validate(doc_text, trace_rows, version_rows[:-1])))

    failed = [name for name, errors in cases if not errors]
    if failed:
        print(f"负向夹具未命中：{','.join(failed)}")
        return 1
    print(f"selftest PASS：基线 0 FAIL；{len(cases)} 个负向夹具全部命中")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="P1 形式系统自检器")
    parser.add_argument("--selftest", action="store_true", help="运行正负夹具")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    for path in (DOC, TRACE, VERSIONS):
        if not path.exists():
            print(f"缺文件：{path}", file=sys.stderr)
            return 1

    doc_text = read_text(DOC)
    trace_rows = load_tsv(TRACE)
    version_rows = load_tsv(VERSIONS)

    if args.selftest:
        return run_selftest(doc_text, trace_rows, version_rows)

    errors = validate(doc_text, trace_rows, version_rows)
    if args.json:
        print(json.dumps({"errors": errors, "trace_rows": len(trace_rows), "version_rows": len(version_rows)}, ensure_ascii=False, indent=2))
    else:
        print("P1 形式系统自检")
        print(f"  公理 30／定义 8／定理 20／目标 10／追溯行 {len(trace_rows)}／版本行 {len(version_rows)}")
        if errors:
            print(f"  FAIL {len(errors)} 项")
            for error in errors:
                print(f"  - {error}")
        else:
            print("  PASS：编号、覆盖、追溯与版本表一致")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())