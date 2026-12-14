# -*- coding: utf-8 -*-
"""008-10 g10-b157：V73 两题 ROW_MINE 落块（4.4BSD-Lite 发布信 128993）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V73.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-13"

TASKS = {
    "V73.4.3.4": dict(
        fname="4.3.4-和解重启的统一基.md", anchor="usenet_mail.messages.128993",
        cid="CL-RM-011953", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1994 年 3 月 1 日的 4.4BSD-Lite 发布信：大学与 USL 已解决 Net/2 相关问题，"
                 "大学得以发布 Lite，并强烈建议以 Lite 替换任何 Net/2 源码或二进制。")),
    "V73.4.5.2": dict(
        fname="4.5.2-致谢条款的文化承.md", anchor="usenet_mail.messages.128993",
        cid="CL-RM-011953", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一发布信：Lite 版权属加州大学及他人，可免费自由再分发，"
                 "无需 AT&T、Novell/USL 或 Regents 的前置许可；若满足致谢、版权声明及其他许可要求，可用于发行产品。")),
}


def block(t):
    return ("<!-- ROW_MINE: {anchor} -->\n"
            "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
            "\n"
            "{summary}引用时按 {lv} 纪律：{disc}，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。\n"
            ).format(batch=BATCH, **t)


paths = {}
for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第73卷*" + "\\**\\" + t["fname"], recursive=True)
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
