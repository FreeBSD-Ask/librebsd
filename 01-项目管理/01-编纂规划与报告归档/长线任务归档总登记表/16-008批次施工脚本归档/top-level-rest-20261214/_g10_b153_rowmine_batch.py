# -*- coding: utf-8 -*-
"""008-10 g10-b153：V14 七题 ROW_MINE 落块（2.9BSD 共同体材料、Net/2 公告）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-9"

TASKS = {
    "V14.1.5.2": dict(
        fname="1.5.2-从修补到功能集成.md", anchor="usenet_mail.messages.6186",
        cid="CL-RM-018095", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("1985 年 1 月 30 日 BOF 总结：2.9 组讨论网络等问题后，同意把可运行软件整编成完整发行，"
                 "分发给 Berkeley 与其他索要者，小组由 seismo 一位成员领导；Harvard 亦在推进 2.9。")),
    "V14.1.5.4": dict(
        fname="1.5.4-共同体参与的早期形态.md", anchor="usenet_mail.messages.6173",
        cid="CL-RM-018093", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("1985 年 1 月 16 日 Bostic 在 seismo 预告 1 月 24 日 USENIX 的 2.9BSD BOF：议题含整合各处散落修复、"
                 "Berkeley 是否出 3.0、把已有基本网络内核交其分发、是否移植 4.2 网络，"
                 "并设 machdep 映射 bug 竞答与 param.h 奖品。")),
    "V14.1.5.5": dict(
        fname="1.5.5-与 4.x 线的双向往来.md", anchor="usenet_mail.messages.91737",
        cid="CL-RM-022873", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1984 年 4 月 Satz 述其站点自 2 月起作 TCP/IP 测试点运行 2.9BSD，"
                 "并称最近消息显示 2.9BSD 已开始随他与 Tektronix 所做的网络改动出货。")),
    "V14.1.8.3": dict(
        fname="1.8.3-修补文化与版本纪律.md", anchor="usenet_mail.messages.393",
        cid="CL-RM-013085", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1984 年 6 月 Satz 在 2.9BSD 上移植 4.2 版 rwho／rwhod 时发现网络代码缺陷，"
                 "贴出 in.h 端口号与 loopback 驱动等补丁，自述已把 loopback 驱动改得更像 4.2。")),
    "V14.1.8.5": dict(
        fname="1.8.5-维护共同体的自组织.md", anchor="usenet_mail.messages.6173",
        cid="CL-RM-018093", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("同一 BOF 预告由 Bostic 在 seismo 发起，自列议题并设难题竞答与门前奖品，"
                 "显示 2.9BSD 维护事务由使用者共同体自行召集与分工。")),
    "V14.6.1.1": dict(
        fname="6.1.1-许可框架的突破面.md", anchor="usenet_mail.messages.128983",
        cid="CL-RM-011947", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("Net/2 公告声明：加州大学董事会 1991 年版权，软件集可不再收费自由再分发，"
                 "且无需 AT&T 或 Berkeley 的前置许可。")),
    "V14.6.1.6": dict(
        fname="6.1.6-一手公告的许可底.md", anchor="usenet_mail.messages.128983",
        cid="CL-RM-011947", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一公告给出发行底账：约 75% 的 4.3BSD-Reno 工具与 C 库（连同手册页与相关文档）及大部分内核，"
                 "并强调内核有显著缺失、不提供任何架构的二进制支持。")),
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
