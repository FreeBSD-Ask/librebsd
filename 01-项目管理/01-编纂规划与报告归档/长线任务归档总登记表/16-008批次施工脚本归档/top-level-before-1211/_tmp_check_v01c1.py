import csv, collections, sys
p = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V01-ch1.tsv"
rows = list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
by = collections.defaultdict(list)
for r in rows:
    by[r["subsection_id"]].append(r)
bad = []
for sid, rs in by.items():
    for r in rs:
        r["T"]=int(r["T"]); r["C"]=int(r["C"]); r["S"]=int(r["S"]); r["D"]=int(r["D"]); r["R"]=int(r["R"]); r["total"]=int(r["total"])
        assert r["total"]==r["T"]+r["C"]+r["S"]+r["D"]+r["R"], (sid, r["candidate_no"], r["total"])
    mx = max(r["total"] for r in rs)
    top = [r for r in rs if r["total"]==mx]
    elig = [r for r in top if r["T"]>=4 and r["S"]>=4]
    sel = [r for r in rs if r["selected"]=="1"]
    if len(sel)!=1: bad.append((sid,"selected!=1",[ (r["candidate_no"],r["total"],r["selected"]) for r in rs])); continue
    s=sel[0]
    if s["total"]!=mx: bad.append((sid,"selected not max",[(r["candidate_no"],r["total"]) for r in rs])); continue
    if s["T"]<4 or s["S"]<4: bad.append((sid,"selected T/S<4",None)); continue
    if len(elig)>1: bad.append((sid,"TIE-需裁决",[(r["candidate_no"],r["title"],r["total"],r["R"]) for r in elig]))
print("subsections:", len(by), "rows:", len(rows))
print("issues:", len(bad))
for b in bad: print(" ", b)
