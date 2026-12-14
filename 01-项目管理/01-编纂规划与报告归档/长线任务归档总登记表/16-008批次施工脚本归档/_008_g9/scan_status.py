import os, re, json
ROOT = "05-卷册大纲"
vols = {"09":9,"19":19,"40":40,"45":45,"67":67,"70":70,"72":72}
out = {}
for d in os.listdir(ROOT):
    m = re.match(r'^第(\d\d)卷', d)
    if not m: continue
    vv = m.group(1)
    if vv not in vols: continue
    counts = {"filled":0,"skeleton":0,"closed":0,"other":0,"total":0}
    base = os.path.join(ROOT, d)
    for dirpath, _, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".md"): continue
            counts["total"] += 1
            try:
                with open(os.path.join(dirpath, fn), "r", encoding="utf-8") as fh:
                    head = fh.read(400)
            except Exception:
                counts["other"] += 1; continue
            mm = re.search(r'^status:\s*(\S+)', head, re.M)
            st = mm.group(1) if mm else "none"
            counts[st if st in ("filled","skeleton","closed") else "other"] += 1
    out[d] = counts
print(json.dumps(out, ensure_ascii=False, indent=1))
