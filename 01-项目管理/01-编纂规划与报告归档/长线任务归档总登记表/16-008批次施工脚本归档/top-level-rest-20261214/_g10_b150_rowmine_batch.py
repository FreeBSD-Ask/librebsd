# -*- coding: utf-8 -*-
"""008-10 g10-b150：V14 四题 ROW_MINE 落块（Net/1 公告 3869）＋例外台账回填。"""
import glob
import os

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-11"
BATCH = "2026-12-11 008-10 补全批 B-6"
ANCHOR = "usenet_mail.messages.3869"
CID = "CL-RM-017661"

TASKS = {
    "V14.3.4.2": ("3.4.2-网络实现的主体位.md",
                  "1988 年 12 月，Bostic 公告 Net/1：TCP 与 IP 代码与当时经 ARPANET 和 Usenet 可得者大致相同，"
                  "TCP 采用 Van Jacobson 的慢启动与动态窗口算法及 Phil Karn 对往返计时算法的修改，"
                  "以提高吞吐、减轻拥塞与重传。"),
    "V14.3.5.1": ("3.5.1-条款框架自成一体.md",
                  "同一公告给出条款框架：加州大学董事会持有版权，软件可自由再分发，且无需 AT&T 或 Berkeley 的任何前置许可；"
                  "发行价 400 美元，订购可经发行办公室电话、邮箱或 uunet 路径。"),
    "V14.3.5.2": ("3.5.2-自由再分发的核心创.md",
                  "Net/1 首版公告声明：该软件集可自由再分发，且无需 AT&T 或 Berkeley 的任何先前许可；"
                  "同一段落同时给出 400 美元发行价与订购渠道。"),
    "V14.8.1": None,  # placeholder never used
}
TASKS.pop("V14.8.1")
TASKS["V14.3.8.1"] = ("3.8.1-独立化链条的第一环.md",
                     "公告自称其为 BSD 网络软件的 first release，并以加州大学版权下可自由再分发、"
                     "无需 AT&T 或 Berkeley 前置许可的条款发行。")

BLOCK_TMPL = ("<!-- ROW_MINE: {anchor} -->\n"
              "**当事人自述**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
              "\n"
              "{summary}引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，"
              "具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。\n")

paths = {}
for sid, (fname, _) in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + fname, recursive=True)
    assert len(hits) == 1, (sid, hits)
    paths[sid] = hits[0]

# 1) 树件
for sid, (fname, summary) in TASKS.items():
    p = paths[sid]
    with open(p, encoding="utf-8", newline="") as f:
        src = f.read()
    assert "status: skeleton" in src, (sid, "not skeleton")
    assert "ROW_MINE" not in src, (sid, "already has block")
    src = src.replace("status: skeleton", "status: filled", 1)
    src = src.rstrip("\n") + "\n\n" + BLOCK_TMPL.format(anchor=ANCHOR, cid=CID, batch=BATCH, summary=summary) + "\n"
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)

# 2) 例外台账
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
        c[ix["status"]] = "supplemented"
        c[ix["resolution_kind"]] = "row_mine"
        c[ix["resolution_ref"]] = f"ROW_MINE:{ANCHOR}"
        c[ix["resolution_claim_id"]] = CID
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
        hit[sid] += 1
assert all(v == 1 for v in hit.values()), hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))
print("done", hit)
