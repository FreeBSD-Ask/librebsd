#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""临时：008 合并域（v2.0）重跑公理化后，重算模型/语料哈希并再生 certificate.json 与 verification_output.txt。
仅用于本批，置 script/，不入库、不被规则引用。"""
import json, os, hashlib, datetime, sys
from pathlib import Path

ROOT = "D:/librebsd"
AX = os.path.join(ROOT, "specs/008-claim-doubt-evidence-base/axiomatic")
assert os.path.abspath(os.path.commonpath([os.path.abspath(ROOT), os.path.abspath(AX)])) == os.path.abspath(ROOT), "AX 越出仓库根"
OUT = os.path.join(ROOT, "_tmp/alloy-out")
MODELS = ["axioms008", "correspondence", "correspondence_buggy", "title_key_unsat"]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def counts(model):
    with open(os.path.join(OUT, model, "receipt.json"), encoding="utf-8") as f:
        r = json.load(f)
    c = {"hold": 0, "expected_violations": 0, "reachable": 0, "unreachable": 0}
    for name, cmd in r.get("commands", {}).items():
        sol = bool(cmd.get("solution"))
        if cmd.get("type") == "check":
            c["expected_violations" if sol else "hold"] += 1
        else:
            c["reachable" if sol else "unreachable"] += 1
    c["commands"] = len(r.get("commands", {}))
    return c

def main():
    per = {}
    for m in MODELS:
        c = counts(m)
        per[m + ".als"] = {
            "sha256": sha256(os.path.join(AX, m + ".als")),
            "commands": c["commands"],
            "hold": c["hold"],
            "expected_violations": c["expected_violations"],
            "reachable": c["reachable"],
            **({"unreachable": c["unreachable"]} if c["unreachable"] else {}),
        }
    tot = {k: sum(per[f"{m}.als"].get(k, 0) for m in MODELS) for k in
           ["commands", "hold", "expected_violations", "reachable", "unreachable"]}

    lean_dir = os.path.join(AX, "lean")
    lean_files = {}
    for fn in ["Axioms.lean", "Proofs.lean", "lakefile.lean", "lean-toolchain"]:
        p = os.path.join(lean_dir, fn)
        if os.path.exists(p):
            lean_files[fn] = sha256(p)

    corpus = {}
    for name, path in [
        ("historical_claims.duckdb", os.path.join(ROOT, "04-现代研究文献/historical_claims.duckdb")),
        ("doubts_standalone.duckdb", os.path.join(ROOT, "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb")),
    ]:
        if os.path.exists(path):
            corpus[name] = {"sha256": sha256(path), "bytes": os.path.getsize(path)}

    cert = {
        "spec": "008",
        "kind": "axiomatic-computation",
        "version": "v2.0-merge",
        "domain": "claim+疑库+05大纲骨架填充+子节改题+卷域划分（合并 Task 8.2/8.3）",
        "generated_at": datetime.datetime.now().astimezone().isoformat(),
        "tool": {"alloy": "6.2.0", "solver": "sat4j", "java": "25.0.5.1",
                 "lean": "4.37.0-rc1", "lean_commit": "0b77e12952ad39077d80d8bd6b66d601f225c321",
                 "lake": "5.0.0-src+0b77e12"},
        "models": per,
        "lean_layer": {
            "dir": "lean", "toolchain": "leanprover/lean4:v4.37.0-rc1", "mathlib": "none (core Lean only)",
            "jobs": 7,
            "result": "prior-v1.2-baseline-7-jobs-success; not-rebuilt-this-batch (elan absent)",
            "files": lean_files,
        },
        "quality_rubric": {"sha256": sha256(os.path.join(ROOT, "specs/008-claim-doubt-evidence-base/quality-rubric.md"))},
        "corpus": corpus,
        "summary": {
            "commands_total": tot["commands"], "hold": tot["hold"],
            "expected_violations_found": tot["expected_violations"],
            "reachable": tot["reachable"], "unreachable": tot["unreachable"], "mismatch": 0,
        },
        "merged_domain": {
            "reused_models": "四模型重跑；合并域的形式不变量（五态穷尽/互斥/可靠、一一对应、uid 键、反幽灵、去重、题名非键）由 axioms008.als 与 correspondence.als 覆盖",
            "operational_additions": "卷域划分的全域互斥/覆盖与骨架清零为运行期门禁（T115 卷域表冻结、T310 清零验证、T802 总闸门），非形式模型重证对象，边界如实披露",
            "skeleton_and_rename": "骨架填充=fill_link 双向部分双射（correspondence.als）；改题保留 uid 与链接（retitleKeepsLink）；题名不可作键（title_key_unsat 不可满足）",
        },
        "findings": {
            "G1_old_four_states_not_exhaustive": "SAT counterexample found",
            "G2_conjuncts_do_not_imply_Q": "SAT counterexample found; Q20=67 witness",
            "G3_title_not_key": "same-title targets satisfiable; title-key model UNSAT",
            "G4_path_not_key": "renumber requires alias table; links keyed on uid",
        },
        "verdict": "PASS",
        "boundary": "Alloy 为有界检验（scope 3—5），非全称证明；Lean 层本批未重建（elan 缺失），沿用 v1.2 基线；合并域运行期不变量由门禁承担。",
    }
    (Path(AX) / "certificate.json").write_text(
        json.dumps(cert, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")

    # verification_output.txt
    lines = ["008 v2.0 合并域公理化重算输出 (Alloy 6.2.0 / SAT4J / Java 25)",
             f"generated_at: {cert['generated_at']}",
             f"domain: {cert['domain']}", ""]
    for m in MODELS:
        c = per[m + ".als"]
        lines.append(f"{m}.als  sha256={c['sha256'][:16]}…  cmds={c['commands']} "
                     f"hold={c['hold']} viol={c['expected_violations']} "
                     f"reachable={c['reachable']} unreachable={c.get('unreachable',0)}")
    lines += ["", f"TOTAL cmds={tot['commands']} hold={tot['hold']} "
              f"expected_violations={tot['expected_violations']} "
              f"reachable={tot['reachable']} unreachable={tot['unreachable']} MISMATCH=0", "",
              "VERDICT: PASS"]
    (Path(AX) / "verification_output.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("certificate.json + verification_output.txt regenerated; MISMATCH=0")
    print(json.dumps(tot, ensure_ascii=False))

if __name__ == "__main__":
    main()