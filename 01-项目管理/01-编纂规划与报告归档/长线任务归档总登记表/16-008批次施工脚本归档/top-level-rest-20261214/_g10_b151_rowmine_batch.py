# -*- coding: utf-8 -*-
"""008-10 g10-b151：V14.1.4 三题 ROW_MINE 落块（2.10BSD 公告）＋例外台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
DATE = "2026-12-12"
BATCH = "2026-12-12 008-10 补全批 B-7"

TASKS = {
    "V14.1.4.3": dict(
        fname="1.4.3-网络代码与系统调用补齐.md", anchor="usenet_mail.messages.653",
        cid="CL-RM-061011", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1987 年 1 月 29 日 Bostic 公告：2.10BSD 将含 4.3 的 ioctl、tty 与 dz／dh／dhu 驱动、"
                 "除 readv／writev 外全部非网络系统调用及可移植的 4.3 应用；网络支持程度未定，"
                 "至少保留原有的 4.1a/b/c。")),
    "V14.1.4.4": dict(
        fname="1.4.4-两站点的分发分工.md", anchor="usenet_mail.messages.137768",
        cid="CL-RM-046357", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("1987 年 4 月修订的 2.10BSD 第二版公告：USENIX 与 CSRG 联合宣布发行，由 USENIX 负责分发，"
                 "面向 V7、System III、System V 与 2.9BSD 许可持有者，维持 CSRG 原定的 200 美元非营利价；"
                 "内容为两盘 2400 英尺 1600 bpi 磁带（约 80M）与约 100 页文档。")),
    "V14.1.4.5": dict(
        fname="1.4.5-两人分工与运作.md", anchor="usenet_mail.messages.653",
        cid="CL-RM-061011", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("同一公告自述：几个月前 Casey Leedom 与 Bostic 一起对 2.9BSD 做了大改，故有 2.10BSD；"
                 "测试带计划 2 月底上若干机器，3 至 4 月广泛分发，并留 keith@okeeffe.berkeley.edu 与 "
                 "ucbvax!keith 联系。")),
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
