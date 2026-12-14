# -*- coding: utf-8 -*-
"""008-6 g6-b046 · V36 14.8.1 T318 填充（FreeBSD 14.0-RELEASE 说明，ref 11502）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b046"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b046-008-6"
now = "2026-12-09 13:00:00"
SRC = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--tag", TAG, "--session", SESSION, "--count", "2"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 1, (cmin, cmax)
print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(2):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The bhyve(8) hypervisor now has optional TPM", "forwarded to the physical TPM.")
q2 = cut("GPU passthrough has been improved in bhyve(8)", "configuration is not yet documented.")

EVS = [
    (evs[0], q1, "14.0 说明记：bhyve 增加可选 TPM 直通；非直接访问，guest 命令转发给物理 TPM（67c26eb2a57c）。", 0.9),
    (evs[1], q2, "同说明记：bhyve 对 AMD 与 Intel GPU 直通有改进；仍是进行中工作，非所有情况可用，配置尚未文档化。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 bhyve 支持可选 TPM 直通（转发模型）——可信计算成为虚拟化目标的一项。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 bhyve 改进 GPU 直通但仍是进行中工作、配置未文档化——图形加速进入虚拟化目标，成熟度有限。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2023-11-20", "day", conf, now, now])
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
    "14.8 讲成熟期的目标重设及其成因；14.8.1 问硬件一侧的成因。14.0 的注记给了虚拟化的两项能力：TPM 直通与 GPU 直通。",
    "引文 A：bhyve 现在支持可选的 TPM（可信平台模块）直通；但它不是直接访问，而是把 guest 的命令转发给物理 TPM。",
    "这句把模型说得很准：TPM 直通是转发，不是把设备整块交给 guest。安全语义与直接访问不同，信任链多了一跳。",
    "引文 B：bhyve 对 AMD 与 Intel GPU 的直通有改进；但这仍是进行中的工作，不是所有情况都能用，配置也尚未文档化。",
    "两项合看，目标重设的硬件成因落在虚拟化：可信计算与图形加速都要在 guest 里可用，宿主才谈得上替代物理机。",
    "thesis 说“TPM 与 GPU 直通等硬件能力要求重设目标，成因落在虚拟化场景”——两段正好对应，方向成立。",
    "但成熟度必须分开写：TPM 直通是可选项、模型清楚；GPU 直通是半成品、配置未成文。同一节里两种成熟度，不能并成一句“支持”。",
    "为什么虚拟化成了目标源？因为服务器场景把“一台机器跑多台 guest”当常态；guest 要可信、要图形，宿主就得提供对应能力。",
    "TPM 转发模型的含义：guest 的度量与密钥操作落到物理 TPM，宿主仍是中间人；好处是兼容，代价是信任边界更复杂。",
    "GPU 直通的含义：图形与计算加速进入 guest；但 IOMMU 分组、驱动版本与设备复位问题让“可用”因机而异。",
    "与 14.8.2 的分工：14.8.2 记组织成因（资助与人力），本节记硬件成因（虚拟化能力）。",
    "与 14.8.3 的分工：14.8.3 记重设落点（虚拟化、密码、文件系统三项），本节记其中虚拟化一项的成因。",
    "与 14.9 的对照：同期 Linux 的 KVM 早已支持 TPM 与 GPU 直通；FreeBSD 的 bhyve 在 14.x 补齐，节奏晚于对手。",
    "对用户的影响：需要 guest 内 TPM 的场景（如新版 Windows、磁盘加密）从“不可能”变为“可试”；GPU 直通从“少数可”变为“更多可”。",
    "对项目的影响：直通能力把 bhyve 从“轻量虚拟机”推向“可替代部分物理机”，测试面随之扩大。",
    "限度：公告用 optional 与 work in progress，不给兼容列表与性能数字；本节不把“支持”读成“稳定”。",
    "小结：14.0 的目标重设有一项硬件成因——虚拟化场景要求 TPM 与 GPU 直通；TPM 用转发模型、GPU 仍是半成品，成熟度须分开记。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b046）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.8-成熟期的目标重设及其具体成因"
p = BASE + r"\14.8.1-目标重设的硬件成因.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.8\nsubsection: 14.8.1\n"
      "thesis: TPM 与 GPU 直通等硬件能力要求重设目标，成因落在虚拟化场景。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b046 以 14.0 注记（ref 11502，L3）TPM／GPU 两段填充；辨析两项成熟度不同\n---\n")
s = (fm + "# 14.8.1 目标重设的硬件成因\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：bhyve 可选 TPM 直通，命令转发给物理 TPM。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：bhyve GPU 直通改进，仍为进行中、配置未文档化。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()