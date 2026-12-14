# -*- coding: utf-8 -*-
"""008-6 g6-b049 · V36 14.4.3 T318 填充（FreeBSD 14.0-RELEASE 说明，ref 11502）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b049"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b049-008-6"
now = "2026-12-09 14:35:00"
SRC = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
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


q1 = cut("OpenSSL has been upgraded to version 3.0.12", "migrated later.")
q2 = cut("Support for asymmetric cryptographic operations has been removed", "modern OpenSSL versions.")

EVS = [
    (evs[0], q1, "14.0 说明记：OpenSSL 升级至 3.0.12（自 1.1.1 大升级）；基本系统多数组件先以向后兼容 API 使用，稍后再迁移。", 0.9),
    (evs[1], q2, "同说明记：内核 OCF 移除对非对称加密操作的支持，因其不被现代 OpenSSL 版本使用——兼容面随库版本收缩。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 OpenSSL 3.0.12 升级与兼容层策略：保留旧 API、迁移推后——迁移以兼容层摊成逐组件改。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记内核 OCF 按现代库版本移除非对称操作——兼容面由库版本界定，不由版本号本身界定。", evs[1]),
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
    "14.4 讲基本系统的密码学基础进入新的世代；14.4.3 问迁移的兼容代价。14.0 的注记给了库面与用户面各一条。",
    "引文 A：OpenSSL 升级到 3.0.12，是相对 1.1.1 的大升级；基本系统多数组件先以向后兼容 API 使用，稍后再迁移。",
    "这句给出兼容策略：先留兼容层，迁移推后。代价是新旧两套 API 在一段时期内并存。",
    "引文 B：内核 OCF 移除对非对称加密操作的支持，因为它们不被现代 OpenSSL 版本使用。",
    "这句给出兼容面的定义方式：由库版本驱动——现代库不需要的，内核就删。兼容边界跟着库版本走。",
    "两段合看，thesis 的两半都成立：旧接口保留（A），兼容面由库版本界定（B）。",
    "但“符号导出”一词在注记中没有对应句；实际机制是 API 兼容与按库版本删能力，不是符号导出层面的保留。辨析须标出这一层。",
    "符号导出（如 libcrypto 的 symbol versioning）是另一层兼容；本节只按文本记 API 与功能两个层面，不把符号导出写进证据。",
    "1.1.1 到达寿命终止是迁移的外部动因：不是 FreeBSD 主动，而是上游停维。这一层要写清。",
    "OCF 一侧的方向相反：内核删能力，因为库已不需要；这与“保留旧接口”形成对照。",
    "两个方向的共同点：都由“现在还有谁在用”决定，而不是由版本先后决定。",
    "与 14.4.1、14.4.2 的分工：14.4.2 记密码库分层（内核与用户空间各自承担），本节记迁移的兼容账。",
    "与 15.5 的呼应：15.x 的后量子准入也会走“先留过渡、后迁移”的路径；14.0 的 OpenSSL 迁移是同一模式的早期样本。",
    "对用户的影响：升级到 14.0 后，依赖旧非对称 API 的自定义组件要检查是否仍被兼容；内核 OCF 的使用者要改走用户态库。",
    "对项目的影响：兼容层把迁移从“一次大改”摊成“逐组件改”，降低版本切换的断裂风险。",
    "限度：注记只给两条，不含兼容层覆盖的具体组件名单与时间表；本节不补。",
    "小结：14.0 的密码迁移以兼容层推进——OpenSSL 3.0.12 升级、基本系统先用兼容 API；OCF 按现代库版本删除非对称操作。符号导出一层无文本依据，不作证据。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b049）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.4-基本系统的密码学基础进入新的世代"
p = BASE + r"\14.4.3-算法迁移的兼容代价.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.4\nsubsection: 14.4.3\n"
      "thesis: 算法迁移须保留旧接口，兼容面由库版本与符号导出界定。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b049 以 14.0 注记（ref 11502，L3）两段填充；辨析“符号导出”无文本依据、仅 API 与功能两层\n---\n")
s = (fm + "# 14.4.3 算法迁移的兼容代价\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：OpenSSL 3.0.12 升级，基本系统先以兼容 API、稍后再迁移。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：OCF 移除非对称操作，因现代 OpenSSL 版本不使用。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()