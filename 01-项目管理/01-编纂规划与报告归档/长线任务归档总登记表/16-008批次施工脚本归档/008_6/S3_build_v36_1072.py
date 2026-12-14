# -*- coding: utf-8 -*-
"""008-6 g6-b038 · V36 10.7.2 T318 填充（FreeBSD 10.0-RELEASE 说明，ref 3910）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b038"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b038-008-6"
now = "2026-12-09 08:35:00"
SRC = "FreeBSD PROJECT. FreeBSD 10.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--tag", TAG, "--session", SESSION, "--count", "3"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 2, (cmin, cmax)
print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 4)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(3):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='3910' and block_index=0").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("On platforms where clang(1) is the default", "no longer built by default.")
q2 = cut("GCC 4.2.1 and libstdc++ are still built", "not the default system compiler.")
q3 = cut("The pkg_add, pkg_create", "install binary packages.")

EVS = [
    (evs[0], q1, "10.0 说明记：在 clang(1) 为默认系统编译器的平台（如 i386、amd64、arm），GCC 与 GNU libstdc 不再默认构建。", 0.9),
    (evs[1], q2, "同说明记：GCC 4.2.1 与 libstdc++ 仍在 pc98 及其他 clang 非默认的平台上默认构建。", 0.9),
    (evs[2], q3, "同说明记：pkg_add／pkg_create／pkg_delete／pkg_info／pkg_updating／pkg_version 六个工具已移除，二进制包安装须用 pkg(7)。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "10.0 说明记 clang 默认平台（i386／amd64／arm）不再默认构建 GCC 与 GNU libstdc——默认工具链的验收以“旧链不再构建”为准。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "同说明记 GCC 4.2.1 与 libstdc++ 仍在 pc98 等 clang 非默认平台默认构建——工具链过渡有平台括号。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "同说明记六个旧 pkg_* 工具已移除、二进制包安装须用 pkg(7)——默认包管理的验收以“旧入口删除”为准。", evs[2]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3910", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2014-01-20", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "10.7 说传统 BSD 用户空间的长期过渡在 10.x 结束，10.7.2 要回答的是：结束怎么验收？10.0 的发行说明恰好给了两条可核的判据。",
    "判据一（引文 A）：在 clang(1) 为默认系统编译器的平台（如 i386、amd64、arm），GCC 与 GNU libstdc 不再默认构建。",
    "这句是“默认工具链”的硬指标：不是 clang 可用，也不是 clang 可选，而是 GCC 不再构建。只有默认换了，旧链才会从构建里退出。",
    "但引文 A 的后半（引文 B）把边界写清楚：GCC 4.2.1 与 libstdc++ 仍在 pc98 及其他 clang 非默认的平台上默认构建。",
    "所以判据一有平台括号：主要平台完成，边缘平台保留旧链。thesis 的“两项判定”成立，但“完成”须加限定语——是主平台范围的完成。",
    "判据二（引文 C）：pkg_add、pkg_create、pkg_delete、pkg_info、pkg_updating、pkg_version 六个旧工具被移除，二进制包安装必须用 pkg(7)，即 pkgng。",
    "这条同样是“默认包管理”的硬指标：旧工具不是弃用，而是删除；入口不再是两个，只剩 pkg(7) 一个。",
    "两项合看，10.x 的过渡验收是“删旧”而不是“增新”：GCC 不建了、pkg_* 删了。删除比新增更能说明过渡完成，因为双轨期结束了。",
    "辨析：thesis 说“过渡完成以默认工具链与默认包管理两项判定”——判据本身成立，两条都能在注记里核到；但“完成”是主平台范围的完成，pc98 等仍用 GCC。建议补一句“两项目前均有平台例外”（待 ykla 批准）。",
    "为什么用“默认”作判据？因为默认决定大多数用户拿到什么。可选安装不改变系统形态，默认构建才会。",
    "为什么用“删除”作判据？因为保留旧工具会延长双轨期；只要旧入口还在，用户与脚本就会继续用它，过渡就没有真正结束。",
    "与 10.1.2 的分工：10.1.2 记 clang 成为默认的过程（谁推动、何时切换）；本节记验收判据（GCC 不再构建）。过程与验收，两节各写一面。",
    "与 10.3.x 的分工：10.3 记包管理成为日常系统入口；本节记旧入口的关闭。入口的开与关，是同一件事的两端。",
    "与 10.8 的呼应：GCC 不再构建也是许可构成改变的一步——GNU 组件在基本系统里减少，BSD／LLVM 组件增加。验收判据与许可治理同向。",
    "时限也要记：10.0 发行于 2014 年 1 月，两项判据在 10.0 注记里同时出现，说明验收与发行同步，不是事后追认。",
    "对读者的提示：判断“过渡是否完成”，找“旧物是否删除／是否不再默认构建”，而不是找“新物是否可用”。新物可用是起点，旧物退出才是终点。",
    "限度：注记只给 10.0 时点的状态；pc98 之后的命运（11.x 的退出）不在本节；两项判据也不覆盖用户空间的全部工具，只覆盖编译器与包管理两条主线。",
    "小结：10.x 的过渡验收以两条删除式判据为准——主平台 GCC 不再默认构建、旧 pkg_* 工具移除；两项均有平台例外，因此“完成”应限主平台，而非全平台一刀切。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref3910#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b038）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）\10.7-10.x：传统 BSD 用户空间开始结束其长期过渡期"
p = BASE + r"\10.7.2-过渡完成的验收步骤.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 10\nsection: 10.7\nsubsection: 10.7.2\n"
      "thesis: 过渡完成以默认工具链与默认包管理两项判定。\ndesigned_at: 2026-11-06\n"
      "section_note: |-\n  2026-12-09 g6-b038 以 10.0 说明（ref 3910，L3）填充；辨析“完成”限主平台、两项均有平台例外\n---\n")
s = (fm + "# 10.7.2 过渡完成的验收步骤\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：clang 默认平台不再默认构建 GCC 与 GNU libstdc。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 1), "说明记：pc98 等 clang 非默认平台仍默认构建 GCC 4.2.1。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 2), "说明记：六个旧 pkg_* 工具移除，二进制包安装须用 pkg(7)。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()