# -*- coding: utf-8 -*-
"""008-6 g6-b050 · V36 14.4.2 T318 填充（FreeBSD 14.0-RELEASE 说明，ref 11502）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b050"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b050-008-6"
now = "2026-12-09 16:10:00"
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


q1 = cut("Support has been added to the kernel crypto", "curve25519.")
q2 = cut("KTLS (the kernel TLS implementation) has added", "TLS 1.0 through 1.3.")

EVS = [
    (evs[0], q1, "14.0 说明记：内核 crypto 增加 XChaCha20-Poly1035 AEAD 支持，并为 curve25519 增加内核 API（8f35841f1f35／0c6274a819ff）。", 0.9),
    (evs[1], q2, "同说明记：KTLS 增加 TLS 1.3 接收卸载；接收卸载覆盖 TLS 1.1—1.3，发送卸载覆盖 TLS 1.0—1.3。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记内核 crypto 新增 AEAD 算法支持与 curve25519 内核 API——内核层承担算法实现，以 API 供上层调用。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 KTLS 接收卸载扩至 TLS 1.3、收发覆盖不同版本区间——内核与用户空间以 KTLS 接口衔接，版本支持不对称。", evs[1]),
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
    "14.4 讲密码学基础进入新世代；14.4.2 问分层怎么划。14.0 的注记给了内核侧两条：算法支持与卸载接口。",
    "引文 A：内核 crypto 增加 XChaCha20-Poly1035 AEAD 支持；并为 curve25519 增加一个内核 API。",
    "这句把内核层的角色写清楚：实现算法、暴露 API。上层不自己算，调用内核接口即可。",
    "引文 B：KTLS 增加 TLS 1.3 接收卸载；接收卸载覆盖 TLS 1.1 至 1.3，发送卸载覆盖 TLS 1.0 至 1.3。",
    "这句把层间接缝写清楚：TLS 由用户空间库协商，加密卸载交给内核；接口是 KTLS。",
    "两段合看，thesis 的两半都成立：内核与用户空间各自承担（A 是内核算法，B 是内核卸载），层间以接口约定衔接（crypto API、KTLS）。",
    "但“各自承担”不是平均分工：内核承担的是可卸载、可并行的部分；协议状态与密钥管理仍在用户空间。",
    "接收与发送的版本区间不对称，这一点值得记：TLS 1.3 的接收卸载先到，发送卸载的覆盖更宽；接口能力按方向分别定义。",
    "与 14.4.3 的分工：14.4.3 记 OpenSSL 迁移的兼容账（用户空间库），本节记内核层与接口；两节合看才是完整分层。",
    "与 14.4.1 的分工：14.4.1 记 OpenSSL 3 上位的历史，本节记上位之后的分层结构。",
    "与 15.5 的呼应：后量子算法若进内核 crypto，也会走“内核实现＋API＋上层调用”的同一路径。",
    "对用户的影响：应用无需知道算法在内核还是库；只要接口在，换实现不影响调用方。",
    "对项目的影响：内核 API 一旦公开，就要考虑稳定与兼容；新增算法比新增接口容易，后者牵动 ABI。",
    "分层的代价也要说：同一算法可能在内核与用户空间各有一份实现，测试与勘误要覆盖两处。",
    "这也是为什么“兼容面由库版本界定”（14.4.3）与“层间以接口衔接”（本节）要分开写：一个讲版本，一个讲边界。",
    "限度：公告只给两条，不含性能数据与接口文档细节；本节不把“支持”读成“默认启用”。",
    "小结：14.0 的密码分层是内核实现算法与卸载、用户空间管协议与密钥，中间以 crypto API 与 KTLS 衔接；接口能力按方向与版本分别定义。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b050）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.4-基本系统的密码学基础进入新的世代"
p = BASE + r"\14.4.2-密码库分层的治理.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.4\nsubsection: 14.4.2\n"
      "thesis: 密码库分层由内核与用户空间各自承担，层间以接口约定衔接。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b050 以 14.0 注记（ref 11502，L3）内核算法＋KTLS 两段填充；辨析分工非平均\n---\n")
s = (fm + "# 14.4.2 密码库分层的治理\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：内核 crypto 增 XChaCha20-Poly1035 与 curve25519 API。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：KTLS 接收卸载扩至 TLS 1.3，收发版本区间不同。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()