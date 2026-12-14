# -*- coding: utf-8 -*-
"""008-7 · g7-b008 V07 第 10 章 P1 库内交叉复核（FR-033）。
逐小节：① 解析 section_note 里的 CL-*／EV-*／usenet:g:id，回库核其存在与引文；
② 对无显式引用的节，用节内拉丁词与章内固有名词对 key_facts／summaries／doubts 做命中探针（只计命中，不判相关）。
只读；输出 TSV 与 Markdown 台账。
"""
import re
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[2]
CLAIM = ROOT / "04-现代研究文献" / "historical_claims.duckdb"
FT = ROOT / "04-现代研究文献" / "05-参考文献全文数据库" / "references_fulltext.duckdb"
DOUBTS = ROOT / "04-现代研究文献" / "06-存疑数据库" / "doubts_standalone.duckdb"
USENET = ROOT / "03-原始史料库" / "11-邮件列表史料" / "07-usenet" / "duckdb" / "usenet_mail.duckdb"
OUT_TSV = ROOT / "script" / "008_7" / "008-7-p1-v07c10.tsv"
OUT_MD = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1" / "008-7-P1库内复核-V07c10-20261207.md"


def parse_front(txt):
    m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    fm = {}
    if m:
        body = m.group(1)
        # section_note block
        nm = re.search(r"^section_note: \|-\n((?:  .*\n?)+)", body, re.M)
        fm["section_note"] = nm.group(1) if nm else ""
        th = re.search(r"^thesis: (.*)$", body, re.M)
        fm["thesis"] = th.group(1) if th else ""
    return fm


def main():
    base = next(p for p in (ROOT / "05-卷册大纲").glob("第07卷*"))
    ch = base / "第10章-争议与反思"
    files = sorted([f for f in ch.rglob("*.md") if re.match(r"10\.\d+\.\d+-", f.name)])
    assert len(files) == 20, len(files)

    cl = duckdb.connect(str(CLAIM), read_only=True)
    ft = duckdb.connect(str(FT), read_only=True)
    db = duckdb.connect(str(DOUBTS), read_only=True)
    us = duckdb.connect(str(USENET), read_only=True) if USENET.exists() else None

    rows = []
    for f in files:
        sub = f.name.split("-")[0]
        fm = parse_front(f.read_text(encoding="utf-8"))
        note = fm.get("section_note", "")
        thesis = fm.get("thesis", "")
        cls = sorted(set(re.findall(r"CL-[A-Za-z0-9-]+", note)))
        evs = sorted(set(re.findall(r"EV-[A-Za-z0-9-]+", note)))
        uss = sorted(set(re.findall(r"usenet:[A-Za-z0-9._-]+:\d+", note)))

        cl_ok = cl_bad = 0
        ev_ok = ev_bad = 0
        us_ok = us_bad = 0
        for c in cls:
            if cl.execute("SELECT count(*) FROM claim WHERE claim_id=?", [c]).fetchone()[0]:
                cl_ok += 1
            else:
                cl_bad += 1
        for e in evs:
            r = cl.execute("SELECT quote FROM evidence WHERE evidence_id=?", [e]).fetchone()
            if r and (r[0] or "").strip():
                ev_ok += 1
            else:
                ev_bad += 1
        if us:
            for u in uss:
                mid = int(u.rsplit(":", 1)[1])
                if us.execute("SELECT count(*) FROM messages WHERE id=?", [mid]).fetchone()[0]:
                    us_ok += 1
                else:
                    us_bad += 1

        # 关键词探针（仅无显式引用的节，或全部节都记，作为 P2 线索）
        # 拉丁词 + 中文专名
        terms = sorted(set(re.findall(r"[A-Za-z][A-Za-z0-9.+-]{2,}", note + " " + thesis)))
        terms = [t for t in terms if t.lower() not in {"the", "and", "for", "with", "unix"}][:8]
        kf_hit = sum(
            ft.execute("SELECT count(*) FROM key_facts WHERE fact_text ILIKE ? OR source_quote ILIKE ?", [f"%{t}%", f"%{t}%"]).fetchone()[0]
            for t in terms
        ) if terms else 0
        sm_hit = sum(
            ft.execute("SELECT count(*) FROM summaries WHERE summary ILIKE ? OR topic_keywords ILIKE ?", [f"%{t}%", f"%{t}%"]).fetchone()[0]
            for t in terms
        ) if terms else 0
        dbt_hit = sum(
            db.execute("SELECT count(*) FROM doubts_to_resolve WHERE doubt_text ILIKE ?", [f"%{t}%"]).fetchone()[0]
            for t in terms
        ) if terms else 0

        status = "resolved" if (cl_ok + ev_ok + us_ok) > 0 and (cl_bad + ev_bad + us_bad) == 0 else (
            "partial" if (cl_ok + ev_ok + us_ok) > 0 else "none")
        rows.append(dict(sub=sub, thesis=thesis, n_cl=len(cls), cl_ok=cl_ok, cl_bad=cl_bad,
                         n_ev=len(evs), ev_ok=ev_ok, ev_bad=ev_bad,
                         n_us=len(uss), us_ok=us_ok, us_bad=us_bad,
                         terms=",".join(terms), kf_hit=kf_hit, sm_hit=sm_hit, dbt_hit=dbt_hit,
                         status=status))

    cl.close(); ft.close(); db.close()
    if us:
        us.close()

    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("sub\tthesis\tcl_ok\tcl_bad\tev_ok\tev_bad\tus_ok\tus_bad\tkf_hit\tsm_hit\tdbt_hit\tstatus\n")
        for r in rows:
            fh.write(f"{r['sub']}\t{r['thesis']}\t{r['cl_ok']}\t{r['cl_bad']}\t{r['ev_ok']}\t{r['ev_bad']}\t{r['us_ok']}\t{r['us_bad']}\t{r['kf_hit']}\t{r['sm_hit']}\t{r['dbt_hit']}\t{r['status']}\n")

    n_res = sum(1 for r in rows if r["status"] == "resolved")
    n_par = sum(1 for r in rows if r["status"] == "partial")
    n_none = sum(1 for r in rows if r["status"] == "none")
    print(f"P1 结果：resolved {n_res}／partial {n_par}／none {n_none}（共 {len(rows)}）")

    lines = ["# 008-7 P1 库内交叉复核：V07 第 10 章（g7-b008）", "",
             "**日期**：2026-12-07｜**工序**：008 T304 P1（FR-033 系统调用疑库／全文库／claim 库）", "",
             "> 口径：逐小节解析 `section_note` 内的 `CL-*`／`EV-*`／`usenet:g:id`，回库核其存在与引文；无显式引用者用节内拉丁词做命中探针（只计命中，不判相关性，留作 P2 线索）。**注意：同节五小节共用一份 `section_note`，故 CL／EV／usenet 核与探针命中数均为节级、非小节级**；小节级差异见各节 thesis。", "",
             "| 小节 | 论点 | CL 核 | EV 核 | usenet 核 | key_facts | summaries | doubts | 判读 |",
             "| ---- | ---- | ----- | ----- | -------- | -------- | -------- | ------ | ---- |"]
    for r in rows:
        lines.append(
            f"| {r['sub']} | {r['thesis']} | {r['cl_ok']}/{r['cl_ok']+r['cl_bad']} | {r['ev_ok']}/{r['ev_ok']+r['ev_bad']} | "
            f"{r['us_ok']}/{r['us_ok']+r['us_bad']} | {r['kf_hit']} | {r['sm_hit']} | {r['dbt_hit']} | {r['status']} |")
    lines += ["", f"**合计**：resolved {n_res}／partial {n_par}／none {n_none}。",
              "", "## 结论与下一步", "",
              "- 10.1／10.2 的 `section_note` 带可回库的 CL／EV／usenet 引用，P1 可核；10.3／10.4 五节**无显式库内引用**，须 P2 联网／全文库检索补证（优先：优先级争议的当事人自述与系统日志、史学自反方法论文献）。",
              "- P1 只登记命中与未命中，不改 `skeleton` 状态；置 `filled` 须待 P2 补证＋P3 落块（FR-031：每节入纲块正文≥1 200 字、≥2 段完整长引文）。",
              "- 本章 24 个 target 在审计主库中 0 claim／0 fill_link，故填充系从零取材，非复用既有判分。"]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"台账 -> {OUT_MD}")


if __name__ == "__main__":
    main()