#!/usr/bin/env python3
"""P1 形式系统自检 ＋ P3 语料域验证器。

用法：
    python verify_axioms_008.py --selftest      # P1 正负夹具
    python verify_axioms_008.py --all           # P1 ＋ P3 全量
    python verify_axioms_008.py --provenance    # 单域（claims/doubts/narrative/reviews/periods/citations）
    python verify_axioms_008.py --fixtures      # T024 六类负向夹具
    python verify_axioms_008.py --json          # 输出证书 JSON
    python verify_axioms_008.py --certificate   # 写 certificate.json 与 verification_output.txt
    python verify_axioms_008.py --stale         # 证书快照是否过期
"""

from __future__ import annotations

import argparse
import copy
import csv
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DOC = BASE / "公理化体系.md"
TRACE = BASE / "traceability.tsv"
VERSIONS = BASE / "versions.tsv"
DATA = BASE / "data"
SNAPSHOT = DATA / "snapshot.json"
FIXTURES = BASE / "fixtures"
CERT = BASE / "certificate.json"
OUTPUT = BASE / "verification_output.txt"

EXPECTED_AXIOMS = {f"A{i:02d}" for i in range(1, 31)}
EXPECTED_DEFS = {f"D{i}" for i in range(1, 9)}
EXPECTED_THEOREMS = {f"T{i}" for i in range(1, 21)}
EXPECTED_GOALS = {f"G{i}" for i in range(1, 11)}
EXPECTED_FRS = {f"FR-{i:03d}" for i in range(1, 14)}
TRACE_COLS = ("goal", "description", "frs", "axioms", "theorems", "evidence", "status")
VERSION_COLS = ("tool", "version", "command", "exit_code", "status", "note")
TABLES = ("provenance", "claims", "citations", "narrative", "periods", "doubts", "reviews", "interpretations")
LEVELS = {"L1", "L2", "L3", "L4", "L5"}
DOUBT_STATUS = {"resolved", "open", "unresolvable", "reclassified_evidence_unavailable", "reclassified_writing_layer", "reclassified_author_decision"}
CERT_VERDICT_OK = {"PASS", "PASS_WITH_GAPS"}


# ---------------------------------------------------------------- P1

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


# ---------------------------------------------------------------- P3

def result(rule: str, title: str, status: str, count: int, detail: list[str] | None = None) -> dict[str, object]:
    return {"rule": rule, "title": title, "status": status, "count": count, "detail": detail or []}


def load_data() -> dict[str, list[dict[str, str]]]:
    data: dict[str, list[dict[str, str]]] = {}
    for name in TABLES:
        path = DATA / f"{name}.tsv"
        data[name] = load_tsv(path) if path.exists() else []
    return data


def check_provenance(data: dict) -> list[dict]:
    rows = data["provenance"]
    bad: list[str] = []
    seen: set[str] = set()
    for row in rows:
        sid = row["source_id"]
        if not sid or sid in seen:
            bad.append(f"{sid or '(空)'}：编号缺失或重复")
        seen.add(sid)
        if not row["local_path"]:
            bad.append(f"{sid}：缺 local_path")
        if not (row["provenance_url"] or row["provenance_commit"] or row["provenance_archive"] or row["local_path"]):
            bad.append(f"{sid}：缺 provenance_url／commit／archive／local_path")
        if not row["content_hash"]:
            bad.append(f"{sid}：缺 content_hash")
        if not row["source_type"]:
            bad.append(f"{sid}：缺 source_type")
        if row["source_layer"] not in {"1", "2", "3", "4", "5"}:
            bad.append(f"{sid}：source_layer 越界")
    return [result("A01", "史料 provenance 闭合（T8／D4）", "pass" if not bad else "fail", len(rows), bad[:20])]


def check_claims(data: dict) -> list[dict]:
    rows = data["claims"]
    ids = {row["claim_id"] for row in rows}
    out: list[dict] = []

    bad_a03 = [row["claim_id"] for row in rows if row["status"] in {"supported", "rejected"} and int(row["supports"] or 0) < 1]
    out.append(result("A03", "非开放 claim 必有支持证据（T1）", "pass" if not bad_a03 else "fail", len(rows), bad_a03[:20]))

    bad_a04 = []
    for row in rows:
        if row["evidence_level"] not in LEVELS:
            bad_a04.append(f"{row['claim_id']}：等级越界 {row['evidence_level']}")
        if row["status"] == "rejected" and int(row["contradicting"] or 0) < 1:
            bad_a04.append(f"{row['claim_id']}：refuted 无反证")
    out.append(result("A04", "状态与证据强度相称（阶梯部分可判）", "fail" if bad_a04 else "partial", len(rows), bad_a04[:20] + ["库内无 confirmed／probable 字段，confirmed 阶梯未判"]))

    bad_a05 = [row["claim_id"] for row in rows if int(row["contradicting"] or 0) > 0 and not row["doubt_ref"]]
    status = "vacuous" if not any(int(row["contradicting"] or 0) > 0 for row in rows) else ("pass" if not bad_a05 else "fail")
    out.append(result("A05", "正反证据并存必登记存疑（T4）", status, len(rows), bad_a05[:20]))

    high = [row for row in rows if row["status"] == "confirmed"]
    bad_a15 = [row["claim_id"] for row in high if int(row["independent_sources"] or 0) < 2]
    out.append(result("A15", "高置信 claim 须独立多源（A26）", "vacuous" if not high else ("pass" if not bad_a15 else "fail"), len(high), bad_a15[:20]))

    bad_a19 = [row["claim_id"] for row in rows if int(row["supports"] or 0) < 1 and not row["doubt_ref"]]
    out.append(result("A19", "声明语料域内无孤儿 claim（T2）", "pass" if not bad_a19 else "fail", len(rows), bad_a19[:20]))

    parent = {row["claim_id"]: row["parent_claim_id"] for row in rows}
    cycles = []
    for start in parent:
        seen: list[str] = []
        node = start
        while node and node in parent and node not in seen:
            seen.append(node)
            node = parent.get(node, "")
        if node and node in seen:
            cycles.append(start)
    out.append(result("A23", "派生关系无环（T16）", "vacuous" if not any(parent.values()) else ("pass" if not cycles else "fail"), len(rows), cycles[:10]))

    disputed = [row["claim_id"] for row in rows if row["status"] == "disputed"]
    interp_count: dict[str, int] = {}
    for row in data["interpretations"]:
        if row["kind"] == "claim_interpretation":
            cid = row["id"].split(":", 1)[-1]
            interp_count[cid] = interp_count.get(cid, 0) + 1
    bad_a06 = [cid for cid in disputed if interp_count.get(cid, 0) < 2]
    out.append(result(
        "A06",
        "争鸣 claim 至少两种解释（T11）",
        "vacuous" if not disputed else ("pass" if not bad_a06 else "fail"),
        len(disputed),
        [f"{cid}：解释数 {interp_count.get(cid, 0)}" for cid in bad_a06[:10]],
    ))

    unreviewed = [row["claim_id"] for row in rows if not row["reviewed_by"]]
    out.append(result("A16", "claim 状态迁移有审阅记录（缺口登记）", "gap" if unreviewed else "pass", len(unreviewed), unreviewed[:20]))
    del ids
    return out


def check_citations(data: dict) -> list[dict]:
    rows = data["citations"]
    sources = {row["source_id"] for row in data["provenance"]}
    claims = {row["claim_id"] for row in data["claims"]}
    bad: list[str] = []
    for row in rows:
        key = f"{row['claim_id']}／{row['evidence_id']}"
        if row["source_id"] not in sources:
            bad.append(f"{key}：source 悬空")
        if row["claim_id"] not in claims:
            bad.append(f"{key}：claim 悬空")
        if not row["anchor"]:
            bad.append(f"{key}：缺 anchor")
        if int(row["quote_len"] or 0) < 1:
            bad.append(f"{key}：引文为空")
        if not re.fullmatch(r"[0-9a-f]{64}", row["quote_sha256"] or ""):
            bad.append(f"{key}：quote_sha256 非法")
    return [
        result("A07", "引文可解析到 Source／Claim（T3／D5）", "pass" if not bad else "fail", len(rows), bad[:20]),
        result("A08", "直接引文逐字保真（需回读原文）", "unverified", len(rows), ["本批只验证坐标与摘要，未回读 references_fulltext 原文"]),
    ]


def check_narrative(data: dict) -> list[dict]:
    rows = data["narrative"]
    bad_a09 = [row["narrative_id"] for row in rows if int(row["claim_count"] or 0) < 1]
    bad_a25 = [row["narrative_id"] for row in rows if int(row["strength"] or 0) > int(row["evidence_strength"] or 0)]
    mapped_sections = set()
    unassigned = 0
    for row in data["claims"]:
        refs = split_ids(row["section_ref"].replace("-C", "-C"))
        if refs:
            mapped_sections |= refs
        else:
            unassigned += 1
    narrative_ids = {row["narrative_id"] for row in rows}
    orphan_units = sorted(mapped_sections - narrative_ids)
    return [
        result("A09", "叙事单元至少映射一个 claim（T6）", "pass" if not bad_a09 else "fail", len(rows), bad_a09[:20]),
        result("A10", "claim 有章节映射或显式未分配（D7）", "pass" if not unassigned else "gap", unassigned, [f"未映射 claim {unassigned} 条；叙事单元 {len(narrative_ids)} 个"]),
        result("A25", "叙事强度不超过证据强度", "pass" if not bad_a25 else "fail", len(rows), bad_a25[:20] + [f"孤儿叙事单元：{x}" for x in orphan_units[:5]]),
    ]


def check_periods(data: dict) -> list[dict]:
    rows = sorted(data["periods"], key=lambda row: int(row["order_index"] or 0))
    bad: list[str] = []
    for expected, row in enumerate(rows, start=1):
        if int(row["order_index"] or 0) != expected:
            bad.append(f"{row['period_id']}：order_index 非连续")
        if int(row["year_start"] or 0) > int(row["year_end"] or 0):
            bad.append(f"{row['period_id']}：起年晚于止年")
        if row["overlaps"] and row["declared_overlap"] != "1":
            bad.append(f"{row['period_id']}：交叠 {row['overlaps']} 未声明")
    ids = {row["period_id"] for row in rows}
    for row in rows:
        for other in split_ids(row["overlaps"]):
            if other not in ids:
                bad.append(f"{row['period_id']}：交叠指向不存在分期 {other}")
    bad_dates = []
    for row in data["citations"]:
        date = row["event_date"]
        if date and not re.fullmatch(r"\d{4}(-\d{2}){0,2}", date):
            bad_dates.append(f"{row['evidence_id']}：{date}")
    return [
        result("A11", "分期有序且交叠显式声明（T5）", "pass" if not bad else "fail", len(rows), bad[:20]),
        result("A12", "事件时间规范（T12，部分）", "pass" if not bad_dates else "fail", len(data["citations"]), bad_dates[:20]),
    ]


def check_doubts(data: dict) -> list[dict]:
    rows = data["doubts"]
    current = [row for row in rows if row["scope"] == "current"]
    archive = [row for row in rows if row["scope"] == "archive"]
    bad: list[str] = []
    for row in rows:
        if row["status"] not in DOUBT_STATUS:
            bad.append(f"{row['doubt_id']}：状态越界 {row['status']}")
        if row["status"] == "resolved" and row["has_summary"] != "1":
            bad.append(f"{row['doubt_id']}：resolved 无结论")
    ids_current = [row["doubt_id"] for row in current]
    if len(ids_current) != len(set(ids_current)):
        bad.append("现行存疑编号重复")
    no_basis = [row["doubt_id"] for row in current if row["status"] == "resolved" and row["has_basis"] != "1"]
    expected_archive = None
    if SNAPSHOT.exists():
        summary = json.loads(SNAPSHOT.read_text(encoding="utf-8")).get("summary", {})
        expected_archive = summary.get("archive_rows")
    archive_ok = expected_archive is None or len(archive) == expected_archive
    return [
        result("A17", "存疑解决留结论（依据缺口登记）", "pass" if not bad else "fail", len(rows), bad[:20]),
        result("A17-basis", "resolved 存疑的依据缺口", "gap" if no_basis else "pass", len(no_basis), no_basis[:20]),
        result("A24", "存疑与反证保留不删（归档）", "pass" if archive_ok else "fail", len(archive), [f"归档 {len(archive)} 条（快照 {expected_archive}）"]),
    ]


def check_reviews(data: dict) -> list[dict]:
    rows = data["reviews"]
    bad: list[str] = []
    for row in rows:
        if not row["review_round"]:
            bad.append(f"{row['review_id']}：缺轮次")
            continue
        if re.fullmatch(r"\d+", row["review_round"]):
            round_no = int(row["review_round"])
            if round_no < 1 and not row["action"].startswith("pilot"):
                bad.append(f"{row['review_id']}：轮次 0 且非试点动作")
        if not row["action"]:
            bad.append(f"{row['review_id']}：缺动作")
        if row["has_notes"] != "1":
            bad.append(f"{row['review_id']}：缺记录")
    ids = [row["review_id"] for row in rows if row["review_id"]]
    if len(ids) != len(set(ids)):
        bad.append("审阅编号重复")
    without_id = sum(1 for row in rows if not row["review_id"])
    return [
        result("A27-records", "审阅记录完整（状态机由 TLC 证）", "pass" if not bad else "fail", len(rows), bad[:20]),
        result("A27-id", "审阅记录缺主键缺口", "gap" if without_id else "pass", without_id, [f"缺 id {without_id} 条"] if without_id else []),
    ]


def check_tlc(data: dict) -> list[dict]:
    receipt = BASE / "tlc-run" / "receipt.json"
    if not receipt.exists():
        return [result("T7", "审阅状态机不跳级（TLC 机检）", "unverified", 0, ["缺 tlc-run/receipt.json"])]
    run = json.loads(receipt.read_text(encoding="utf-8"))
    ok = run.get("exit_code") == 0 and "no error" in str(run.get("result", "")).lower()
    detail = [f"{run.get('version')}", f"states={run.get('distinct_states')}"]
    negative = run.get("negative_control", {})
    if negative:
        detail.append(f"跳级变异体 exit={negative.get('exit_code')}")
    return [result("T7", "审阅状态机不跳级（TLC 机检）", "pass" if ok else "fail", int(run.get("distinct_states") or 0), detail)]


def check_interpretations(data: dict) -> list[dict]:
    rows = data["interpretations"]
    claims = {row["claim_id"] for row in data["claims"]}
    bad: list[str] = []
    for row in rows:
        if row["kind"] == "claim_interpretation":
            cid = row["id"].split(":", 1)[1]
            if cid not in claims:
                bad.append(f"{row['id']}：claim 不在语料域")
    return [result("A06-evidence", "解释／争鸣记录可解析", "pass" if not bad else "fail", len(rows), bad[:10])]


def compute_gaps(data: dict) -> dict[str, int]:
    claims = data["claims"]
    return {
        "claim_without_section": sum(1 for row in claims if not row["section_ref"]),
        "claim_without_reviewed_by": sum(1 for row in claims if not row["reviewed_by"]),
        "doubt_resolved_without_basis": sum(1 for row in data["doubts"] if row["scope"] == "current" and row["status"] == "resolved" and row["has_basis"] != "1"),
        "evidence_without_event_date": sum(1 for row in data["citations"] if not row["event_date"]),
        "review_without_id": sum(1 for row in data["reviews"] if not row["review_id"]),
    }


def check_gaps(data: dict, snapshot: dict) -> list[dict]:
    actual = compute_gaps(data)
    expected = {name: count for name, count in snapshot.get("summary", {}).get("gaps", [])}
    bad = [f"{name}：快照 {expected.get(name)}／实测 {actual[name]}" for name in actual if expected.get(name) != actual[name]]
    return [result("A18", "缺口登记与快照一致（A29／T19）", "pass" if not bad else "fail", sum(actual.values()), bad + [f"{k}={v}" for k, v in actual.items()])]


def fingerprint(data_dir: Path = DATA) -> tuple[str, list[dict]]:
    manifest = []
    for path in sorted(data_dir.glob("*.tsv")):
        manifest.append({"file": path.name, "rows": sum(1 for _ in path.open(encoding="utf-8")) - 1, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    digest = hashlib.sha256("".join(item["sha256"] for item in manifest).encode("ascii")).hexdigest()
    return digest, manifest


def check_fingerprint(snapshot: dict) -> list[dict]:
    digest, manifest = fingerprint()
    recorded = snapshot.get("fingerprint")
    issues = []
    if digest != recorded:
        issues.append(f"实测指纹 {digest[:16]}… ≠ 快照 {str(recorded)[:16]}…")
    recorded_files = {item["file"]: item["sha256"] for item in snapshot.get("files", [])}
    for item in manifest:
        if recorded_files.get(item["file"]) != item["sha256"]:
            issues.append(f"{item['file']}：sha256 与快照不一致")
    return [result("A30", "证书绑定快照指纹（T20／D8）", "pass" if not issues else "fail", len(manifest), issues)]


CHECKS = {
    "provenance": check_provenance,
    "claims": check_claims,
    "citations": check_citations,
    "narrative": check_narrative,
    "periods": check_periods,
    "doubts": check_doubts,
    "reviews": check_reviews,
    "interpretations": check_interpretations,
    "tlc": check_tlc,
}


def run_corpus(selected: list[str] | None = None) -> tuple[list[dict], dict, dict]:
    if not SNAPSHOT.exists():
        raise SystemExit("缺 data/snapshot.json；先运行 extract_corpus.py")
    data = load_data()
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    results: list[dict] = []
    for name, function in CHECKS.items():
        if selected and name not in selected:
            continue
        results.extend(function(data))
    if not selected or "gaps" in selected:
        results.extend(check_gaps(data, snapshot))
    if not selected or "certificate" in selected:
        results.extend(check_fingerprint(snapshot))
    return results, data, snapshot


def verdict_of(results: list[dict]) -> str:
    if any(item["status"] == "fail" for item in results):
        return "FAIL"
    soft = any(item["status"] in {"gap", "unverified", "partial"} for item in results)
    return "PASS_WITH_GAPS" if soft else "PASS"


def print_results(results: list[dict]) -> None:
    for item in results:
        print(f"  [{item['status']:10s}] {item['rule']:10s} {item['title']}（n={item['count']}）")
        for line in item["detail"][:5]:
            print(f"             - {line}")


# ---------------------------------------------------------------- T024 fixtures

def run_fixtures() -> int:
    if not SNAPSHOT.exists():
        print("缺 data/snapshot.json", file=sys.stderr)
        return 1
    data = load_data()
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    specs = sorted(FIXTURES.glob("*.json"))
    if not specs:
        print("无夹具", file=sys.stderr)
        return 1
    failed = []
    for spec_path in specs:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        mutated = copy.deepcopy(data)
        for mutation in spec["mutations"]:
            row = mutated[mutation["table"]][mutation["index"]]
            row.update(mutation["changes"])
        results: list[dict] = []
        for function in CHECKS.values():
            results.extend(function(mutated))
        results.extend(check_gaps(mutated, snapshot))
        fired = {item["rule"] for item in results if item["status"] == "fail"}
        ok = spec["expect"] in fired
        print(f"  [{'PASS' if ok else 'MISS'}] {spec['name']}：期望 {spec['expect']} 命中；实际 {sorted(fired)}")
        if not ok:
            failed.append(spec["name"])
    if failed:
        print(f"夹具未命中：{','.join(failed)}")
        return 1
    print(f"fixtures PASS：{len(specs)}／{len(specs)} 命中")
    return 0


# ---------------------------------------------------------------- certificate

def build_certificate(results: list[dict], snapshot: dict) -> dict:
    versions = load_tsv(VERSIONS) if VERSIONS.exists() else []
    runs = {}
    for name in ("alloy-run", "tlc-run", "lean-build"):
        receipt = BASE / name / "receipt.json"
        if receipt.exists():
            runs[name] = json.loads(receipt.read_text(encoding="utf-8"))
    gaps = compute_gaps(load_data())
    return {
        "spec": "007-annex-008",
        "title": "历史编纂的公理化证明",
        "generated_at": datetime.date.today().isoformat(),
        "corpus": {
            "corpus_date": snapshot.get("corpus_date"),
            "fingerprint": snapshot.get("fingerprint"),
            "claims_db": snapshot.get("claims_db"),
            "claims_db_sha256": snapshot.get("claims_db_sha256"),
            "doubts_db": snapshot.get("doubts_db"),
            "doubts_db_sha256": snapshot.get("doubts_db_sha256"),
            "files": snapshot.get("files"),
        },
        "versions": versions,
        "runs": runs,
        "checks": results,
        "gaps": gaps,
        "verdict": verdict_of(results),
        "boundary": {
            "proves": "历史编纂方法在声明语料域内的相对一致、相对充分、相对完备",
            "does_not_prove": ["历史真值", "绝对完备", "解释唯一"],
            "unverified": ["A08 逐字保真（未回读原文）", "A04 强度阶梯（库内无 confirmed／probable）", "A21／A22 许可与翻译（库内无字段）", "全体系形式化（D-04 限定 5 条核心引理）"],
        },
    }


def write_certificate(cert: dict) -> None:
    CERT.write_text(json.dumps(cert, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    counts = {row["file"]: row["rows"] for row in cert["corpus"].get("files", [])}
    lines = [
        "007 annex 008 验证输出",
        f"生成日期：{cert['generated_at']}",
        f"判决：{cert['verdict']}",
        f"语料域：{cert['corpus']['corpus_date']}（claim {counts.get('claims.tsv', '?')}／evidence {counts.get('citations.tsv', '?')}／source {counts.get('provenance.tsv', '?')}）",
        f"快照指纹：{cert['corpus']['fingerprint']}",
        "",
        "检查项：",
    ]
    for item in cert["checks"]:
        lines.append(f"  {item['status']:10s} {item['rule']:10s} {item['title']} n={item['count']}")
    lines.append("")
    lines.append("已披露缺口：")
    for name, count in cert["gaps"].items():
        lines.append(f"  {name} = {count}")
    lines.append("")
    lines.append("边界：只证声明语料域内的相对性质；不证历史真值、绝对完备、解释唯一。")
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="007 annex 008 验证器")
    parser.add_argument("--selftest", action="store_true", help="P1 正负夹具")
    parser.add_argument("--all", action="store_true", help="P1 ＋ P3 全量")
    parser.add_argument("--fixtures", action="store_true", help="T024 负向夹具")
    parser.add_argument("--json", action="store_true", help="输出证书 JSON")
    parser.add_argument("--certificate", action="store_true", help="写证书与可读输出")
    parser.add_argument("--stale", action="store_true", help="检查证书是否过期")
    for name in TABLES:
        parser.add_argument(f"--{name}", action="store_true", help=f"只跑 {name} 域")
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

    p1_errors = validate(doc_text, trace_rows, version_rows)
    if args.stale:
        if not CERT.exists():
            print("无证书：stale")
            return 1
        cert = json.loads(CERT.read_text(encoding="utf-8"))
        digest, _ = fingerprint()
        ok = cert.get("corpus", {}).get("fingerprint") == digest
        print(f"证书快照{'一致' if ok else '不一致（stale）'}：{digest}")
        return 0 if ok else 1

    if args.fixtures:
        return run_fixtures()

    selected = [name for name in TABLES if getattr(args, name)]
    if args.json or args.certificate:
        results, _, snapshot = run_corpus(selected or None)
        cert = build_certificate(results, snapshot)
        if args.certificate:
            write_certificate(cert)
        if args.json:
            print(json.dumps(cert, ensure_ascii=False, indent=2))
        else:
            print(f"判决：{cert['verdict']}")
            print_results(results)
            print(f"证书：{CERT}")
        return 0 if cert["verdict"] in CERT_VERDICT_OK else 1

    selected = [name for name in TABLES if getattr(args, name)]
    if not selected and not args.all:
        print("P1 形式系统自检")
        print(f"  公理 30／定义 8／定理 20／目标 10／追溯行 {len(trace_rows)}／版本行 {len(version_rows)}")
        if p1_errors:
            print(f"  FAIL {len(p1_errors)} 项")
            for error in p1_errors:
                print(f"  - {error}")
            return 1
        print("  PASS：编号、覆盖、追溯与版本表一致")
        return 0

    results, _, snapshot = run_corpus(selected or None)
    print("P1 形式系统自检")
    if p1_errors:
        print(f"  FAIL {len(p1_errors)} 项")
        for error in p1_errors:
            print(f"  - {error}")
    else:
        print("  PASS：编号、覆盖、追溯与版本表一致")
    print("P3 语料域检查")
    print_results(results)
    verdict = verdict_of(results)
    print(f"判决：{verdict}")
    return 0 if verdict in CERT_VERDICT_OK and not p1_errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
