# -*- coding: utf-8 -*-
"""008-10 g10-b155：V14 三题 ROW_MINE 落块（2.9.1 到货、1985 BOF 双线对照）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-11"

TASKS = {
    "V14.1.3.4": dict(
        fname="1.3.4-2.9.1BSD 的修订间隔.md", anchor="usenet_mail.messages.402",
        cid="CL-RM-010074", lv="L2", head="背景性材料",
        disc="以上为背景性材料，非当事人一手证词",
        summary=("1984 年 8 月，Roman Rycerz 报告 2.9.1BSD 在上周到货，等候三个月，"
                 "并称在富士 160 与 Emulex 控制器上首次启动成功；帖中并提十五个月的等待。")),
    "V14.1.7.1": dict(
        fname="1.7.1-双线之间的资源此消彼长.md", anchor="usenet_mail.messages.6186",
        cid="CL-RM-018095", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("1985 年 1 月 30 日 BOF 总结：2.9 场讨论热烈并决定整编完整发行；4.x 场未举行，"
                 "因无 Berkeley 人员到场，与会者转述 McKusick 称 4.3 已备发布但陷法律纠纷。")),
    "V14.1.7.6": dict(
        fname="1.7.6-双线未合流与各自收束.md", anchor="usenet_mail.messages.6186",
        cid="CL-RM-018095", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("同一总结记 4.x 场未举行且无 Berkeley 人员到场，2.9 组则自行整编发行并分送 Berkeley 与他人；"
                 "两场在同一时点各自处置。")),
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
