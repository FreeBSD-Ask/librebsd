# -*- coding: utf-8 -*-
"""T301 候选检索原型 v3（只读临时脚本，不入库）。
倒排索引 + 卷级路由 + BM25（title/thesis 文档）。
"""
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TD = ROOT / "05-卷册大纲" / "映射" / "title-design"
AUDIT = ROOT / "04-现代研究文献" / "historical_claims_audit.duckdb"
CLAIMS = ROOT / "04-现代研究文献" / "historical_claims.duckdb"
GROUP7 = {3, 7, 23, 38, 41, 60, 62}

ascii_re = re.compile(r"[A-Za-z][A-Za-z0-9_.+-]*")
year_re = re.compile(r"(1[5-9]\d{2}|20\d{2})")
STOP_EN = {
    "the", "and", "for", "with", "from", "that", "this", "was", "were", "are",
    "has", "have", "had", "not", "but", "its", "their", "which", "will", "would",
    "can", "could", "may", "might", "into", "than", "then", "when", "where",
}


def norm(text: str) -> str:
    return unicodedata.normalize("NFKC", text or "").lower()


def tokens(text: str) -> list[str]:
    t = norm(text)
    out = []
    for w in ascii_re.findall(t):
        w = w.lower()
        if w in STOP_EN or len(w) < 2:
            continue
        out.append("w:" + w)
        base = re.split(r"[._+-]", w)[0]
        if base != w and len(base) >= 2 and base not in STOP_EN:
            out.append("w:" + base)
    for y in year_re.findall(t):
        out.append("y:" + y)
    for seg in re.findall(r"[\u4e00-\u9fff]+", t):
        for i in range(len(seg) - 1):
            out.append("b:" + seg[i : i + 2])
    return out


def load_targets() -> dict[str, dict]:
    con = duckdb.connect(str(AUDIT), read_only=True)
    rows = con.execute(
        "SELECT target_uid,target_id,level,parent_uid,title,path FROM target_set WHERE status='active'"
    ).fetchall()
    con.close()
    return {
        r[0]: {"uid": r[0], "tid": r[1], "level": r[2], "parent": r[3], "title": r[4], "path": r[5]}
        for r in rows
    }


def load_theses() -> dict[str, str]:
    theses = {}
    for p in sorted(TD.glob("V*.tsv")):
        with p.open(encoding="utf-8") as f:
            header = f.readline().rstrip("\n").split("\t")
            idx = {name: i for i, name in enumerate(header)}
            for line in f:
                fs = line.rstrip("\n").split("\t")
                if len(fs) <= idx["thesis"]:
                    continue
                vol = fs[idx["vol"]].lstrip("0") or "0"
                tid = f"{vol}.{fs[idx['chapter']]}.{fs[idx['section']]}.{fs[idx['order']]}"
                theses[tid] = fs[idx["thesis"]]
    return theses


def main() -> None:
    targets = load_targets()
    theses = load_theses()
    subsecs = [v for v in targets.values() if v["level"] == "subsec"]

    docs = []  # (uid, vol, tf, dl)
    df = Counter()
    vol_tokens: dict[int, Counter] = defaultdict(Counter)
    for s in subsecs:
        sec = targets.get(s["parent"], {})
        ch = targets.get(sec.get("parent", ""), {})
        vol = targets.get(ch.get("parent", ""), {})
        vol_no = int(s["path"].split("/")[1])
        thesis = theses.get(s["tid"], "")
        text = " ".join([s["title"]] * 3 + [thesis] * 2 + [sec.get("title", ""), ch.get("title", "")])
        toks = tokens(text)
        tf = Counter(toks)
        docs.append((s["uid"], vol_no, tf, len(toks)))
        for k in tf:
            df[k] += 1
        for node in (s, sec, ch, vol):
            if node:
                vol_tokens[vol_no].update(set(tokens(node.get("title", ""))))
    n = len(docs)
    avgdl = sum(d[3] for d in docs) / max(n, 1)
    idf = {k: math.log(1 + (n - v + 0.5) / (v + 0.5)) for k, v in df.items()}
    common = {k for k, v in df.items() if v / n > 0.12}

    postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for i, (_, _, tf, _) in enumerate(docs):
        for tok, f in tf.items():
            postings[tok].append((i, f))

    def search(text: str, topk: int = 10):
        q = Counter(tokens(text))
        q = Counter({k: v for k, v in q.items() if k not in common})
        # 卷级路由
        vol_score = Counter()
        for vol_no, vt in vol_tokens.items():
            vol_score[vol_no] = sum(idf.get(k, 0.0) * min(v, 3) for k, v in vt.items() if k in q)
        top_vols = {v for v, _ in vol_score.most_common(3)}
        scores = defaultdict(float)
        for tok, qf in q.items():
            idf_v = idf.get(tok)
            if not idf_v:
                continue
            for i, f in postings.get(tok, ()):
                uid, vol_no, _, dl = docs[i]
                scores[i] += idf_v * (f * 2.2) / (f + 1.2 * (0.25 + 0.75 * dl / avgdl))
        ranked = []
        for i, sc in scores.items():
            uid, vol_no, _, _ = docs[i]
            if vol_no not in top_vols:
                sc *= 0.2
            ranked.append((sc, uid))
        ranked.sort(reverse=True)
        return ranked[:topk], sorted(top_vols)

    con = duckdb.connect(str(CLAIMS), read_only=True)
    con.execute(f"ATTACH '{AUDIT}' AS au (READ_ONLY)")
    rows = con.execute(
        """
        SELECT s.claim_id, c.claim_text
          FROM au.slot_assignment s JOIN claim c USING(claim_id)
         WHERE s.verdict='UNDECIDED'
           AND CAST(regexp_extract(s.claim_id,'[0-9]+$') AS BIGINT) % 10 = 7
         ORDER BY s.claim_id LIMIT 8
        """
    ).fetchall()
    con.close()

    for cid, text in rows:
        print("=" * 100)
        print(f"{cid}\n  CLAIM: {text[:260]}")
        top, vols = search(text, 8)
        print(f"  top_vols={vols}")
        for sc, uid in top:
            t = targets[uid]
            mark = "*" if int(t["path"].split("/")[1]) in GROUP7 else " "
            print(f"   {mark}{sc:7.2f}  {t['tid']:10s} {t['title']}")

    con = duckdb.connect(str(CLAIMS), read_only=True)
    con.execute(f"ATTACH '{AUDIT}' AS au (READ_ONLY)")
    rows = con.execute(
        """
        SELECT c.claim_text
          FROM au.slot_assignment s JOIN claim c USING(claim_id)
         WHERE s.verdict='UNDECIDED'
           AND CAST(regexp_extract(s.claim_id,'[0-9]+$') AS BIGINT) % 10 = 7
         ORDER BY s.claim_id LIMIT 200
        """
    ).fetchall()
    con.close()
    hits = 0
    for (text,) in rows:
        top, _ = search(text, 5)
        vols = {int(targets[u]["path"].split("/")[1]) for _, u in top}
        if vols & GROUP7:
            hits += 1
    print(f"\ntop5 含本卷域卷: {hits}/200", file=sys.stderr)


if __name__ == "__main__":
    main()
