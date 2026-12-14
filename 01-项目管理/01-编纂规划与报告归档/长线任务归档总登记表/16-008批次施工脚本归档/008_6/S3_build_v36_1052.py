# -*- coding: utf-8 -*-
"""008-6 g6-b039 · V36 10.5.2 T318 填充（FreeBSD 10.0-RELEASE 说明，ref 3910）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b039"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b039-008-6"
now = "2026-12-09 08:55:00"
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


q1 = cut("BIND has been removed from the base system.", "local DNS resolution functionality with DNSSEC.")
q2 = cut("Note that it is not a replacement of BIND#", "still available in the Ports Collection.")
q3 = cut("With this change, nslookup and dig", "installing dns/bind-tools port.")

EVS = [
    (evs[0], q1, "10.0 说明记：BIND 自基本系统移除，NLnet Labs 维护的 unbound(8) 引入，提供带 DNSSEC 的本地 DNS 解析功能。", 0.9),
    (evs[1], q2, "同说明记：unbound 不是 BIND 的替代品，最新 BIND 仍在 Ports Collection 提供。", 0.9),
    (evs[2], q3, "同说明记：nslookup 与 dig 不再属于基本系统，改用 host(1) 与 drill(1)，或安装 dns/bind-tools 端口取得。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "10.0 说明记 BIND 移出基本系统、unbound 接入作本地 DNS 解析（含 DNSSEC）——新件职责限于本地解析，范围明确收窄。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "同说明记 unbound 不是 BIND 替代品、最新 BIND 仍在 Ports——权威服务能力被移出基本系统而非消失。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "同说明记 nslookup／dig 移出基本系统、改用 host／drill 或 dns/bind-tools 端口——专门化细到查询工具层。", evs[2]),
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
    "10.5 讲基本系统服务开始以更专门化的组件替换历史实现；10.5.2 要问的是：专门化具体长什么样。10.0 的 DNS 换件是一个完整样本。",
    "引文 A：BIND 从基本系统移除；NLnet Labs 维护的 unbound(8) 被引进，提供带 DNSSEC 的本地 DNS 解析功能。",
    "注意措辞是“本地 DNS 解析”，不是全功能 DNS 服务器。范围被明确收窄：新件只做递归／缓存解析，不做权威服务。",
    "引文 B 把分工写进公告：unbound 明确不是 BIND 的替代品，最新 BIND 仍在 Ports Collection 提供。基本系统管本地解析，权威服务交给 port。",
    "引文 C 细到工具层：nslookup 与 dig 不再属于基本系统，用户改用 host(1) 与 drill(1)，或安装 dns/bind-tools 端口取得。",
    "连查询工具也分工：常用查询留在基本系统（host／drill），BIND 专属工具移出。专门化不是换一个更大的件，而是把职责切细。",
    "thesis 说“服务组件趋向专用实现，专门化降低单件复杂度”——样本支持：unbound 比 BIND 小、职责单一；BIND 的权威服务能力移到 port。",
    "但专门化不是免费的：功能从“随系统来”变成“要另装”，用户须知道去哪找；BIND 用户要装 port 才能拿回原能力，查询工具也要另装。",
    "所以“降低单件复杂度”成立，“降低系统复杂度”则不成立——组件简单了，组合路径多了。辨析补这一句即可，thesis 本身不必改。",
    "与 10.5.3 的分工：10.5.3 记替换的兼容要求（接口与行为），本节记替换的方向（范围收窄）与代价（功能迁移）。",
    "与 10.8 的关系要分清：BIND 不是 GNU 组件，这次换件属工程与安全考虑，不是许可治理；许可线另在 10.8。",
    "为什么选 unbound？DNSSEC 支持、代码规模、许可（BSD 类）三项都合；公告只写维护方与功能，理由留给读者推断。",
    "时间点也重要：10.0 发行于 2014 年 1 月；BIND 在基本系统多年，这次移除是“服务专门化”的标志性一步，与 clang 换 GCC 同期。",
    "专门化的安全面也值得记：unbound 带 DNSSEC，本地解析默认获得验证能力；BIND 的完整能力仍在 port，但不再由基本系统背书。",
    "对读者的提示：看到“某服务被替换”，先问新件是否同范围；若是子集，就要找被移出的功能去了哪——port、外部服务，还是直接取消。",
    "从 10.x 全程看，这与 clang 换 GCC、pkg 换 pkg_* 同属“删旧增专”的同一手法：基本系统只留窄职责，通用能力外移。",
    "限度：公告只列 DNS 一例；“服务组件趋向专用”是归纳，不能由一例证明全书；本节按样本记方向，不做趋势统计。",
    "小结：10.0 的 DNS 换件把专门化写成范围收窄＋功能迁移：unbound 管本地解析，BIND 与查询工具移入 port；单件复杂度下降，组合复杂度上升。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref3910#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b039）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）\10.5-基本系统服务开始以更专门化的组件替换历史实现"
p = BASE + r"\10.5.2-服务组件的专门化.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 10\nsection: 10.5\nsubsection: 10.5.2\n"
      "thesis: 服务组件趋向专用实现，专门化降低单件复杂度。\ndesigned_at: 2026-11-06\n"
      "section_note: |-\n  2026-12-09 g6-b039 以 10.0 说明（ref 3910，L3）DNS 换件三引文填充；辨析单件降复杂度、系统升组合复杂度\n---\n")
s = (fm + "# 10.5.2 服务组件的专门化\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：BIND 移除、unbound 接入作本地解析（含 DNSSEC）。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 1), "说明记：unbound 非 BIND 替代品，BIND 仍在 Ports。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 2), "说明记：nslookup／dig 移出基本系统，改用 host／drill 或端口。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()