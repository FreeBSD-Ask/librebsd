import csv, hashlib, io, os

ROOT = r"D:\librebsd"
TD = os.path.join(ROOT, "05-卷册大纲", "映射", "title-design")
ledger = os.path.join(TD, "V01.tsv")
cand = os.path.join(TD, "title_candidate", "V01-ch1.tsv")
ok = os.path.join(TD, "approved", "V01.title.ok")
appr = os.path.join(TD, "approvals.tsv")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


raw = io.open(ledger, encoding="utf-8").read().lstrip("\ufeff")
lines = raw.split("\n")
if lines and lines[-1] == "":
    lines.pop()
hdr = lines[0].split("\t")
assert hdr == ["subsection_id", "vol", "chapter", "section", "title", "thesis",
               "order", "source_count", "sources", "status"], hdr
rows = [ln.split("\t") for ln in lines[1:]]
assert len(rows) == 370, len(rows)

# 选中题
sel = {}
for r in csv.DictReader(open(cand, encoding="utf-8"), delimiter="\t"):
    if r["selected"] == "1":
        assert r["subsection_id"] not in sel
        sel[r["subsection_id"]] = r["title"]
assert len(sel) == 30, len(sel)

# 步 1：T121 加 status_pre008，仅第 1 章置空
hdr2 = hdr + ["status_pre008"]
out1 = ["\t".join(hdr2)]
for c in rows:
    pre = c[9]
    st = "" if c[2] == "1" else c[9]
    out1.append("\t".join(c + [pre])[:-0] if False else "\t".join(c[:9] + [st, pre]))
io.open(ledger, "w", encoding="utf-8", newline="\n").write("\n".join(out1) + "\n")
sha1 = sha(ledger)
print("step1 sha", sha1, "blanked", sum(1 for c in rows if c[2] == "1"))

# 步 2：T311 第 1 章改题，status=final
out2 = ["\t".join(hdr2)]
n_changed = 0
for c in rows:
    sid = c[0]
    pre = c[9]
    title = c[4]
    st = "" if c[2] == "1" else c[9]
    if c[2] == "1":
        if sid in sel:
            title = sel[sid]
            st = "final"
            n_changed += 1
        else:
            raise SystemExit("missing candidate for " + sid)
    out2.append("\t".join(c[:4] + [title] + c[5:9] + [st, pre]))
assert n_changed == 30, n_changed
io.open(ledger, "w", encoding="utf-8", newline="\n").write("\n".join(out2) + "\n")
sha2 = sha(ledger)
print("step2 sha", sha2, "changed", n_changed)

# title.ok
io.open(ok, "w", encoding="utf-8", newline="\n").write(
    "kind=title\nvol=V01\ntitle_count=370\nledger_sha256=%s\n"
    "approved_by=ykla\napproved_at=2026-12-06\n"
    "note=008-5 T311 改题落账（第 1 章 30 行 title→选中题、status=final；"
    "status_pre008 存原 final 可回退；title_version=2 记 target_identity 与 approvals；"
    "第三十九件 H3 要求已批卷无 draft 故取 final；supersedes 52419dd6）\n" % sha2
)

# approvals 两行
prev = "52419dd6d03106ced1733bb4c87344a44b303e21bf2c86b6f065e8d3d6164b05"
with io.open(appr, "a", encoding="utf-8", newline="\n") as f:
    f.write("title\tV01\t370\t%s\tykla\t2026-12-06\t"
            "008-5 T121 改题进度置空（整卷加 status_pre008 存原 final；"
            "第 1 章 30 行 status 置空待 T317 重拟＝retitle-V01-c1；"
            "第 2—10 章 340 行保留 final；title/thesis 未动；"
            "ykla 2026-12-06 授权 domain_group5＝008-5 负责；supersedes %s）\n"
            % (sha1, prev[:12]))
    f.write("title\tV01\t370\t%s\tykla\t2026-12-06\t"
            "008-5 T311 改题落账（第 1 章 30 行 title→选中题、status=final；"
            "status_pre008 存原 final 可回退；title_version=2 记 target_identity；"
            "第三十九件 H3 要求已批卷无 draft 故取 final；supersedes T121 置空 %s）\n"
            % (sha2, sha1[:12]))
print("ok+approvals written")
