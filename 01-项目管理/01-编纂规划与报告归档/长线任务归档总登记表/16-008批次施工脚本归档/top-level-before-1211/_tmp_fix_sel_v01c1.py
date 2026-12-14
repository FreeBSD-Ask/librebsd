import csv, collections
p = r"D:\librebsd\05-卷册大纲\映射\title-design\title_candidate\V01-ch1.tsv"
rows = list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
cols = list(rows[0].keys())
by = collections.OrderedDict()
for r in rows:
    by.setdefault(r["subsection_id"], []).append(r)

def num(x): return int(x)

ties = []
for sid, rs in by.items():
    for r in rs:
        r["_tot"] = sum(num(r[c]) for c in ("T","C","S","D","R"))
        assert r["_tot"] == num(r["total"])
    mx = max(r["_tot"] for r in rs)
    top = [r for r in rs if r["_tot"] == mx and num(r["T"]) >= 4 and num(r["S"]) >= 4]
    if not top:
        top = [r for r in rs if r["_tot"] == mx]
    mR = max(num(r["R"]) for r in top)
    finalists = [r for r in top if num(r["R"]) == mR]
    for r in rs:
        r["selected"] = "0"
    # default pick = smallest candidate_no among finalists
    pick = sorted(finalists, key=lambda r: num(r["candidate_no"]))[0]
    pick["selected"] = "1"
    if len(finalists) > 1:
        ties.append((sid, [(r["candidate_no"], r["title"], r["_tot"], r["R"]) for r in finalists]))
    # sanity: exactly one selected
    assert sum(1 for r in rs if r["selected"] == "1") == 1

with open(p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
    w.writeheader()
    for r in rows:
        w.writerow({c: r[c] for c in cols})

print("rewrote", p, "rows", len(rows))
print("true ties needing adjudication:", len(ties))
for sid, fs in ties:
    print(" ", sid, fs)
