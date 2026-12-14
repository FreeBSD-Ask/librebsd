"""008-9 T302 疑库归卷候选（v0）：按疑点文本＋关键词与 dg9 七卷标题／小节标题术语重合，
产候选 target_uid 清单。**不写 doubt_review_008_g9、不判四态**——四态（RETAIN／PLACE／
CLOSE／REJECT）须人工复核签署；本脚本只做归卷候选与计数，供 T302 人工批。

规则：
- 术语抽取复用 judge_port.extract_terms（ASCII 词权重 2、中文二元组 1）。
- 卷标题分 + 小节最高分；top 需 ≥ MIN_SCORE 且 ≥ 2×second 才判候选，否则 UNMAPPED。
- 旧卷路径仅记录（old_vol），不作硬映射；一切键于不可变 target_uid（FR-022）。
"""

import csv
import json
import re
import sys
from collections import Counter

import duckdb

sys.path.insert(0, "script/_008_g9")
import judge_port as jp  # noqa: E402

BASE = "script/_008_g9"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
TARGETS = f"{BASE}/targets_g9_scale.tsv"
MIN_SCORE = 6
MARGIN = 2.0
BATCH = "t302-g9-20261207"

# 旧 19/24 卷 → dg9 候选卷的先验（标题级，provisional）：
#   09 netbsd的历史 → V40；10 openbsd的历史 → V45（技术专题；历史面属 V44/dg4）；
#   15 许可证哲学与法律分析 → V72（法律实务）；21 传播渠道与工具生态 → V67（会议网络）。
# 其余旧卷不作 dg9 候选（其新落点在他组）；非卷路径走纯关键词。
OLD_VOL_DG9 = {
    "09": [40],
    "10": [45],
    "15": [72],
    "21": [67],
}


def term_weight(t):
    return 2 if t.isascii() else 1


def load_targets():
    vols = {}
    with open(TARGETS, encoding="utf-8") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            vals = line.rstrip("\n").split("\t")
            if len(vals) < len(header):
                vals += [""] * (len(header) - len(vals))
            r = dict(zip(header, vals))
            parts = (r.get("path") or "").split("/")
            if len(parts) < 2:
                continue
            try:
                vol = int(parts[1])
            except ValueError:
                continue
            vols.setdefault(vol, []).append(r)
    return vols


def load_vol_titles():
    """卷标题：取 `卷域划分.tsv`（vol_no,vol_title,subsec_count,claim_count,domain_group）。"""
    titles = {}
    with open("05-卷册大纲/映射/卷域划分.tsv", encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            f = line.rstrip("\n").split(",")
            if len(f) < 5:
                continue
            try:
                vol = int(f[0])
            except ValueError:
                continue
            titles[vol] = ",".join(f[1:len(f) - 3])
    return titles


def main():
    vols = load_targets()
    subsec_idx = jp.build_subsec_index(
        [r for vs in vols.values() for r in vs]
    )
    vol_titles = load_vol_titles()
    vol_terms = {vol: jp.extract_terms(t) for vol, t in vol_titles.items() if vol in vols}
    dg9_vols = sorted(vol_terms)

    con = duckdb.connect(DOUBT_DB, read_only=True)
    rows = con.execute(
        "SELECT id, outline_path, doubt_text, doubt_keywords, doubt_type, resolution_status "
        "FROM doubts_to_resolve ORDER BY id"
    ).fetchall()
    con.close()

    old_vol_re = re.compile(r"第(\d\d)卷-([^/]+)")
    out = []
    tally = Counter()
    for did, path, text, keywords, dtype, rstatus in rows:
        m = old_vol_re.search(path or "")
        old_vol = m.group(1) if m else ""
        kw_text = keywords or ""
        try:
            kw_list = json.loads(kw_text) if kw_text.strip().startswith("[") else []
            kw_text = " ".join(str(x) for x in kw_list)
        except Exception:
            pass
        terms = jp.extract_terms((text or "") + " " + kw_text)
        # 旧卷先验过滤：旧卷不在 OLD_VOL_DG9 → 不属 dg9（记 OUT_OF_GROUP）；
        # 在 → 只在该先验卷内评分；非卷路径 → 全 dg9 评分。
        if old_vol and old_vol not in OLD_VOL_DG9:
            out.append({
                "doubt_id": did,
                "old_vol": old_vol,
                "doubt_type": dtype or "",
                "resolution_status": rstatus or "",
                "cand_vol": "",
                "target_uid": "",
                "top_score": 0,
                "second_score": 0,
                "verdict": "OUT_OF_GROUP",
                "doubt_text": (text or "")[:120],
            })
            tally["OUT_OF_GROUP"] += 1
            continue
        cand_vols = OLD_VOL_DG9[old_vol] if old_vol else dg9_vols
        scores = {}
        best_subsec = {}
        for vol in cand_vols:
            title_score = sum(term_weight(t) for t in terms if t in vol_terms[vol])
            idx = subsec_idx.get(vol) or {}
            # 每个小节累计其标题命中的术语权重和；卷分取最佳小节
            per_sub = {}
            for t in terms:
                uids = idx.get(t)
                if not uids:
                    continue
                w = term_weight(t)
                for uid in uids:
                    per_sub[uid] = per_sub.get(uid, 0) + w
            if per_sub:
                sub_uid, sub_score = max(per_sub.items(), key=lambda kv: kv[1])
            else:
                sub_uid, sub_score = None, 0
            scores[vol] = 2 * title_score + sub_score
            best_subsec[vol] = sub_uid if sub_score >= 3 else None
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        top_vol, top_score = ranked[0]
        second = ranked[1][1] if len(ranked) > 1 else 0
        need = MIN_SCORE if len(cand_vols) > 1 else MIN_SCORE - 2
        if top_score >= need and top_score >= MARGIN * max(second, 1):
            verdict = "CANDIDATE"
            target_uid = best_subsec.get(top_vol) or f"V-{top_vol:03}"
            tally[str(top_vol)] += 1
        else:
            verdict = "UNMAPPED"
            target_uid = ""
            top_vol = 0
            tally["UNMAPPED"] += 1
        out.append({
            "doubt_id": did,
            "old_vol": old_vol,
            "doubt_type": dtype or "",
            "resolution_status": rstatus or "",
            "cand_vol": f"V-{top_vol:03}" if top_vol else "",
            "target_uid": target_uid,
            "top_score": top_score,
            "second_score": second,
            "verdict": verdict,
            "doubt_text": (text or "")[:120],
        })

    cols = ["doubt_id", "old_vol", "doubt_type", "resolution_status", "cand_vol",
            "target_uid", "top_score", "second_score", "verdict", "doubt_text"]
    with open(f"{BASE}/t302_candidates_g9.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for d in out:
            fh.write("\t".join(str(d[c]) for c in cols) + "\n")

    cand = [d for d in out if d["verdict"] == "CANDIDATE"]
    summary = {
        "batch": BATCH,
        "total_doubts": len(out),
        "candidate": len(cand),
        "unmapped": len(out) - len(cand),
        "per_vol": {k: v for k, v in sorted(tally.items())},
        "old_vol_path_rows": sum(1 for d in out if d["old_vol"]),
        "note": "候选清单仅供 T302 人工复核；未写 doubt_review_008_g9、未判四态",
    }
    with open(f"{BASE}/t302_summary_g9.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
