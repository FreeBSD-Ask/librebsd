#!/usr/bin/env python3
"""008-4 T301 试点：候选物色与复核单生成（v2 路由版，只读）。

输出 script/_008_g4_pilot/review_sheet.tsv，列：
claim_id, origin, v0_vol, routed_vol, level, status, claim_type, time_start,
ev_rows, first_hand, banned, has_hash, has_anchor, source_db, claim_text,
fact_text, quote, candidates
"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\librebsd")
PILOT = ROOT / "script" / "_008_g4_pilot"
STOP = set("的了与和及或在从到为是有无之其这那不很也都就而年月日了着过地得所把被让给对向由以便等个")
VOLS = {20, 30, 44, 47, 48, 66, 75}


def terms(text: str):
    out = set()
    low = text.lower()
    for m in re.finditer(r"[a-z0-9][a-z0-9.+\-_]{1,}", low):
        out.add(m.group(0))
    chars = list(text)
    for i in range(len(chars) - 1):
        a, b = chars[i], chars[i + 1]
        if "\u4e00" <= a <= "\u9fff" and "\u4e00" <= b <= "\u9fff":
            bg = a + b
            if not (set(bg) & STOP):
                out.add(bg)
    return out


def vol_of_path(path: str):
    try:
        return int(path.split("/")[1])
    except (ValueError, IndexError):
        return 0


def vol_no(uid: str):
    s = (uid or "").strip()
    if s.startswith("V-") and s[2:].isdigit():
        return int(s[2:])
    return None


def main():
    targets = []
    with open(PILOT / "targets_g4_pilot.tsv", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        idx = {k: i for i, k in enumerate(header)}
        for line in f:
            fld = line.rstrip("\n").split("\t")
            if len(fld) < len(header):
                continue
            if fld[idx["level"]] != "subsec":
                continue
            uid = fld[idx["target_uid"]]
            path = fld[idx["path"]]
            v = vol_of_path(path)
            if v not in VOLS:
                continue
            targets.append((uid, v, path, fld[idx["title"]]))

    index = {}
    for i, (uid, v, path, title) in enumerate(targets):
        for t in terms(title):
            index.setdefault(t, []).append(i)

    rows = json.load(open(PILOT / "claims_g4_pilot.json", encoding="utf-8"))
    by_claim = {}
    order = []
    for r in rows:
        cid = r["claim_id"]
        if cid not in by_claim:
            by_claim[cid] = []
            order.append(cid)
        by_claim[cid].append(r)

    out = []
    for cid in order:
        recs = by_claim[cid]
        r0 = recs[0]
        origin = r0.get("origin") or "v0"
        v0 = (r0.get("v0_vol") or "").strip()
        routed = (r0.get("routed_vol") or "").strip()
        vol = vol_no(v0) if origin == "v0" else vol_no(routed)
        text = r0.get("claim_text") or ""
        scores = {}
        for t in terms(text):
            w = 2 if t.isascii() else 1
            for i in index.get(t, []):
                if vol is not None and targets[i][1] != vol:
                    continue
                scores[i] = scores.get(i, 0) + w
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], targets[kv[0]][2]))[:4]
        cand = []
        for i, s in ranked:
            uid, v, path, title = targets[i]
            cand.append(f"{uid}|{path}|{title}|{s}")
        if not cand:
            pool = [t for t in targets if vol is None or t[1] == vol][:2]
            cand = [f"{u}|{p}|{ti}|0" for u, v, p, ti in pool]

        ev = next((x for x in recs if x.get("evidence_id")), recs[0])
        clean = lambda s: (s or "").replace("\n", " ").replace("\t", " ").replace("\r", " ")
        quote = clean(ev.get("quote"))[:260]
        fact = clean(ev.get("fact_text"))[:120]
        src = clean(ev.get("source_db"))
        fh = "1" if ev.get("first_hand") else "0"
        ban = "1" if ev.get("banned_source") else "0"
        th = "1" if (ev.get("text_hash") or "") else "0"
        an = "1" if (ev.get("anchor") or "") else "0"
        fields = [
            cid, origin, v0 or "", routed or "",
            r0.get("evidence_level") or "", r0.get("claim_status") or "",
            r0.get("claim_type") or "", r0.get("time_start") or "",
            str(len(recs)), fh, ban, th, an, src,
            clean(text)[:420], fact, quote, " ;; ".join(cand),
        ]
        assert len(fields) == 18, (cid, len(fields))
        out.append("\t".join(fields))

    hdr = ["claim_id", "origin", "v0_vol", "routed_vol", "level", "status", "claim_type",
           "time_start", "ev_rows", "first_hand", "banned", "has_hash", "has_anchor",
           "source_db", "claim_text", "fact_text", "quote", "candidates"]
    with open(PILOT / "review_sheet.tsv", "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(hdr) + "\n")
        for line in out:
            f.write(line + "\n")
    print(f"rows={len(out)} targets={len(targets)}")


if __name__ == "__main__":
    main()
