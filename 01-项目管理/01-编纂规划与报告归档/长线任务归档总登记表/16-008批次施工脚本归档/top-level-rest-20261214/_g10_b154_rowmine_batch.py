# -*- coding: utf-8 -*-
"""008-10 g10-b154：V14 五题 ROW_MINE 落块（2.9BSD 起点、2.11BSD 公告）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-10"

TASKS = {
    "V14.1.1.1": dict(
        fname="1.1.1-小型机支线的移植起点与长维护.md", anchor="usenet_mail.messages.353",
        cid="CL-RM-010066", lv="L2", head="背景性材料",
        disc="以上为背景性材料，非当事人一手证词",
        summary=("1983 年 6 月用户致电 UCB 得知 2.9BSD 磁带已进入发行最后准备，许可材料前一日寄出，"
                 "签回后即可就绪。")),
    "V14.1.1.5": dict(
        fname="1.1.5-维持支线的少数人.md", anchor="usenet_mail.messages.832",
        cid="CL-RM-010665", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("2.11BSD 公告由 USENIX 分发，技术问题只列 Steven M. Schultz 一处联系；"
                 "公告称自 1989 年 1 月 2.10.1BSD 起持续工作，并以 PDP-11 二十周年为纪念。")),
    "V14.1.10.1": dict(
        fname="1.10.1-小机型线的生命力.md", anchor="usenet_mail.messages.832",
        cid="CL-RM-010665", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一公告以“庆祝 PDP-11 二十周年”定位 2.11BSD，并称自 1989 年 1 月 2.10.1BSD 发布后"
                 "工作持续未断，汇入 comp.bugs.2bsd 上的全部修复与改动。")),
    "V14.1.10.2": dict(
        fname="1.10.2-支线先行达成完整系统.md", anchor="usenet_mail.messages.832",
        cid="CL-RM-010665", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("公告列出 2.11BSD 自 4.3BSD 补齐的缺失件：klog、namei 缓存与参数封装调用序列、"
                 "readv／writev 系统调用、shadow 口令、TMSCP 独立驱动、Pronet 与 LH／DH IMP 网络、"
                 "可移植 ar 格式、UMR 重写、traceroute 所需 IP 修改与长文件名。")),
    "V14.1.10.4": dict(
        fname="1.10.4-年表公告与存世带的共同作证.md", anchor="usenet_mail.messages.832",
        cid="CL-RM-010665", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一公告给出：两盘 2400 英尺 1600 bpi 或一盒 TK50（约 80M）加约 100 页文档，"
                 "USENIX 非营利价 200 美元；长文件名改动使前版不兼容，须 coldstart kit。")),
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
