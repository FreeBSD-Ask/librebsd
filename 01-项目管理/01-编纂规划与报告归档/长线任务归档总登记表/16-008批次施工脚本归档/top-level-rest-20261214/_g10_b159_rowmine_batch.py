# -*- coding: utf-8 -*-
"""008-10 g10-b159：V14 两题 ROW_MINE 落块（2.11BSD 活跃开发 224192）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-15"

TASKS = {
    "V14.1.8.1": dict(
        fname="1.8.1-用户群存续与数十年维护.md", anchor="usenet_mail.messages.224192",
        cid="CL-RM-108464", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("2000 年 11 月 Healy 在 OpenBSD 版本号讨论中以 2.9、2.10 与仍在活跃开发的 2.11BSD 为例，"
                 "说明 PDP-11 支线的长期存续。")),
    "V14.1.10.3": dict(
        fname="1.10.3-去向落在当代维护社区.md", anchor="usenet_mail.messages.224192",
        cid="CL-RM-108464", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("同一讨论中 Healy 称 2.11BSD 仍在活跃开发，并据此认为 OpenBSD 采用 V2.10 编号有先例。")),
}


def block(t):
    return ("<!-- ROW_MINE: {anchor} -->\n"
            "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
            "\n"
            "{summary}引用时按 {lv} 纪律：{disc}，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。\n"
            ).format(batch=BATCH, **t)


paths = {}
for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    paths[sid] = hits[0]

for sid, t in TASKS.items():
    p = paths[sid]
    with open(p, encoding="utf-8", newline="") as f:
        src = f.read()
    assert "status: skeleton" in src, (sid, "not skeleton")
    assert "ROW_MINE" not in src, (sid, "already has block")
    src = src.replace("status: skeleton", "status: filled", 1)
    src = src.rstrip("\n") + "\n\n" + block(t) + "\n"
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)

with open(EXC, encoding="utf-8", newline="") as f:
    lines = f.read().split("\n")
hdr = lines[0].split("\t")
ix = {n: i for i, n in enumerate(hdr)}
hit = {k: 0 for k in TASKS}
for k, ln in enumerate(lines):
    if not ln:
        continue
    c = ln.split("\t")
    sid = c[ix["subsection_id"]]
    if sid in TASKS:
        assert c[ix["status"]] == "open", (sid, c[ix["status"]])
        t = TASKS[sid]
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "row_mine"
        c[ix["resolution_ref"]] = "ROW_MINE:" + t["anchor"]
        c[ix["resolution_claim_id"]] = t["cid"]
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
        hit[sid] += 1
assert all(v == 1 for v in hit.values()), hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("done", hit)
