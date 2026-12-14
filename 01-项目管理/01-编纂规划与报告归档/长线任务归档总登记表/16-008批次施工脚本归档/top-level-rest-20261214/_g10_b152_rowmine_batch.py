# -*- coding: utf-8 -*-
"""008-10 g10-b152：V14 六题 ROW_MINE 落块（2.10BSD 状态帖 705、Net/1 公告 3869）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-8"

TASKS = {
    "V14.1.6.1": dict(
        fname="1.6.1-2.10.1BSD 的修订节点.md", anchor="usenet_mail.messages.705",
        cid="CL-RM-061013", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1989 年 1 月 13 日 Casey Leedom 述 2.10BSD 末版状态：磁带已刻并送测试站点验证启动，"
                 "11/73 与需 RL 启动的系统尚有启动问题；若 Keith Bostic 16 日返回后无重大修复即按现状分发，"
                 "预计月底前交 USENIX。")),
    "V14.1.6.3": dict(
        fname="1.6.3-以维护者署名为口径.md", anchor="usenet_mail.messages.705",
        cid="CL-RM-061013", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一状态帖由 Casey Leedom 署名，文中分提 Keith Bostic 从 POSIX 会议的返回时点与刻带计划，"
                 "并给出“月底前交 USENIX”的安排，维护事务由两人共同推进。")),
    "V14.1.6.4": dict(
        fname="1.6.4-修订间隔与维护强度.md", anchor="usenet_mail.messages.705",
        cid="CL-RM-061013", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一帖称第二版（也是最后版）已含可用、稳定、快速的网络，仅限有 supervisor space 的系统，"
                 "另含未测试的内核浮点模拟器、可用 Fortran 与 lpr、更快的 stdio，核心较首版更稳定；"
                 "收尾以一次刻带与测试完成。")),
    "V14.1.6.5": dict(
        fname="1.6.5-修订内容的可证边界.md", anchor="usenet_mail.messages.705",
        cid="CL-RM-061013", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一帖自陈边界：启动问题在部分机型未全解，浮点模拟器“未测试”，网络仅限 supervisor space，"
                 "并称配置后内核在各系统看起来正常；可证程度止于当事人自述与测试站点实践。")),
    "V14.3.4.3": dict(
        fname="3.4.3-后续扩大的底册源.md", anchor="usenet_mail.messages.3869",
        cid="CL-RM-017661", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("Net/1 首版公告称完整文件清单随消息附出，正文可见 XNSrouted、hostname、ping、rshd、telnet、"
                 "arp、htable、rcp、ruptime、comsat、ifconfig、rdist 等用户级程序条目。")),
    "V14.3.4.6": dict(
        fname="3.4.6-发行公告的文档据.md", anchor="usenet_mail.messages.3869",
        cid="CL-RM-017661", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("本消息即 BSD 网络软件首版发行公告，其构成叙述（标准用户级应用连同手册页与相关文档、"
                 "部分内核与 C 库支持）直接出自公告原文，并声明完整清单附于消息。")),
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
