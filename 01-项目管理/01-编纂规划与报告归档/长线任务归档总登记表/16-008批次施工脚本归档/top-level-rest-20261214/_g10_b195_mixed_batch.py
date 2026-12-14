# -*- coding: utf-8 -*-
"""008-10 g10-b195：V14 四题落块（1.7.4／1.7.5／1.8.6 ROW_MINE；1.8.4 DOC_MINE D2）＋台账回填。"""
import glob

ROOT = r"D:\librebsd"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V14.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V14.tsv"
DATE = "2026-12-13"
BATCH = "2026-12-13 008-10 补全批 B-49"
BATCH_ID = "t307-g10-b195"
BIB = ("The Unix Heritage Society. Recent Updates to the Unix Archive[EB/OL]. "
       "https://www.tuhs.org/Archive/updates[2026-11-16].")

TASKS = {
    "V14.1.7.4": dict(
        kind="row", fname="1.7.4-概念下传的滞后与走样.md",
        anchor="usenet_mail.messages.50278", cid="CL-RM-023187", lv="L3", head="二手转述",
        disc="以上为邮件列表二手转述，非当事人一手证词",
        summary=("1987 年 1 月 Kulawiec 称其经 seismo 与 iuvax 取得的 2.9BSD 版本已做大量改动，"
                 "支持 TCP/IP，并移植了多数 4.3 工具，过载前运行尚好。")),
    "V14.1.7.5": dict(
        kind="row", fname="1.7.5-年表对齐作为叙述前提.md",
        anchor="usenet_mail.messages.402", cid="CL-RM-010074", lv="L2", head="背景性材料",
        disc="以上为背景性材料，非当事人一手证词",
        summary=("1984 年 8 月 Roman Rycerz 报告 2.9.1BSD 到货，等候三个月，帖中并提十五个月等待。")),
    "V14.1.8.4": dict(
        kind="d2", fname="1.8.4-持续至今的补丁发行.md",
        ref="10744", cid="CL-RM-496053", lv="L3", head="网页存档",
        disc="以上为公开文献记载（官方文档或同时代报道），非当事人直接证词",
        summary=("TUHS 增补日志记 2018 年 12 月 23 日 Steven Schultz 制作 2.11BSD 第 451 号补丁"
                 "并存入发行目录，官方发行物持续修正。")),
    "V14.1.8.6": dict(
        kind="row", fname="1.8.6-当事材料偏倚的对冲.md",
        anchor="usenet_mail.messages.628", cid="CL-RM-013091", lv="L4", head="当事人自述",
        disc="以上为邮件列表当事人一手自述，属过程性证据",
        summary=("1986 年 8 月新闻转帖：2.9BSD 原发行网络不能直接工作、需相当工夫修正，性能尚好，"
                 "且 2.9BSD 从来不是公有领域。")),
}


def block(t):
    if t["kind"] == "row":
        return ("<!-- ROW_MINE: {anchor} -->\n"
                "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
                "\n"
                "{summary}引用时按 {lv} 纪律：{disc}，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。\n"
                ).format(batch=BATCH, **t)
    return ("<!-- DOC_MINE: ref{ref}#url -->\n"
            "**{head}**（证据等级：{lv}，来源：`historical_claims.duckdb.claim.{cid}`；{batch}）\n"
            "\n"
            "{summary}引文出处：{bib}；访问日 {date}。引文按 {lv} 纪律：{disc}，"
            "具体结论仍须回核原文与同期一手材料，不应单独引为定论。\n"
            ).format(batch=BATCH, bib=BIB, date=DATE, **t)


for sid, t in TASKS.items():
    hits = glob.glob(ROOT + r"\05-卷册大纲\第14卷*" + "\\**\\" + t["fname"], recursive=True)
    assert len(hits) == 1, (sid, hits)
    p = hits[0]
    with open(p, encoding="utf-8", newline="") as f:
        src = f.read()
    assert "status: skeleton" in src, (sid, "not skeleton")
    assert "ROW_MINE" not in src and "DOC_MINE" not in src, (sid, "already has block")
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
        c[ix["resolution_kind"]] = "row_mine" if t["kind"] == "row" else "doc_mine"
        c[ix["resolution_ref"]] = ("ROW_MINE:" + t["anchor"]) if t["kind"] == "row" else f"ref:{t['ref']}"
        c[ix["resolution_claim_id"]] = t["cid"]
        c[ix["registered_date"]] = DATE
        lines[k] = "\t".join(c)
        hit[sid] += 1
assert all(v == 1 for v in hit.values()), hit
with open(EXC, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

with open(SUP, encoding="utf-8", newline="") as f:
    sup = f.read()
if not sup.endswith("\n"):
    sup += "\n"
sup += (f"{'V14.1.8.4'}\tcorpus_gap\t10744\tCL-RM-496053\tweb_archive\tprimary\tD2\t{BATCH_ID}\tsupplemented\t"
        f"ref10744#url TUHS 增补日志\n")
with open(SUP, "w", encoding="utf-8", newline="\n") as f:
    f.write(sup)
print("done", hit)
