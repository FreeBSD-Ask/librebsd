# -*- coding: utf-8 -*-
"""008-6 g6-b054 · V36 14.1.1／14.1.2 T318 填充（14.0 注记 ref 11502 两段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b054"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b054-008-6"
now = "2026-12-09 20:05:00"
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
                        "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(4):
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


q1 = cut("The project no longer provides armv6 artifacts with 14.0-RELEASE.",
         "All available hardware is supported by the regular riscv64 architecture.")
q2 = cut("FreeBSD 15.0 is not expected to include support for 32-bit platforms other than armv7.",
         "The armv6, i386, and powerpc platforms are deprecated and will be removed.")
q3 = cut("We expect to support armv7 as a Tier 2 architecture in FreeBSD 15.0 and stable/15.",
         "We will provide an update on the status of armv7 for both 15.x and 16.x at the time of 15.0 release.")
q4 = cut("However, all 32-bit platforms are Tier-2 or Tier-3,",
         "support for individual ports should be expected to degrade as upstreams deprecate 32-bit platforms.")

EVS = [
    (evs[0], "14.0 说明记：14.0 不再提供 armv6 制品；MIPS 架构及相关硬件支持已移除，MIPS 在 13-STABLE 上保留至其生命期结束；riscv64sf 软浮点变体退役，全部硬件由标准 riscv64 支持。", 0.9),
    (evs[1], "14.0 说明记（未来发行）：15.0 预期不再支持 armv7 以外的 32 位平台；armv6、i386、powerpc 已弃用并将移除；64 位系统仍可运行旧 32 位二进制。", 0.9),
    (evs[2], "14.0 说明记（未来发行）：预期在 15.0 与 stable/15 中将 armv7 作为 Tier 2 架构支持，但也预计 armv7 可能在 16.0 移除；15.x 与 16.x 的 armv7 状态将在 15.0 发行时更新。", 0.9),
    (evs[3], "14.0 说明记（未来发行）：全部 32 位平台均属 Tier-2 或 Tier-3，单个 port 的支持预期随上游弃用 32 位平台而退化。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记第四代平台边界：armv6 制品停供、MIPS 移除（13-STABLE 保留至生命期结束）、riscv64sf 退役——平台集合的上限由发行说明逐项点名，而非由档位表单独呈现。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记未来发行将不再支持 armv7 以外的 32 位平台，armv6／i386／powerpc 弃用并移除——边界在 14.x 期内即以前瞻声明固定，且保留 64 位系统运行旧 32 位二进制一条兼容路径。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记预期 armv7 以 Tier 2 进入 15.0 与 stable/15，同时预告可能在 16.0 移除——档位以“一级＋二级”两层为主，且二级档位本身带退出预告。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记全部 32 位平台属 Tier-2 或 Tier-3，port 支持随上游弃用而退化——档位并非静态标签，其实际支持强度随生态收缩。", evs[3]),
]
for idx, (ev, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid,
               [q1, q2, q3, q4][idx], "en", fact, "quote", "2023-11-20", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1 = [
    "14.1 讲从多架构扩张转向有限而稳定的平台集合；14.1.1 问这个集合的上限由什么划定。14.0 的发行说明给了一份很具体的名单。",
    "引文 A（硬件架构支持）：14.0 不再提供 armv6 制品；MIPS 架构及相关硬件支持已移除；MIPS 在 13-STABLE 上保留至其生命期结束；riscv64sf 软浮点变体退役，全部硬件由标准 riscv64 支持。",
    "这一段同时做了三件事：停供（armv6 制品）、移除（MIPS）、退役（riscv64sf）；并且给出了一条过渡承诺（13-STABLE 保留至生命期结束）。",
    "引文 B（未来发行说明）：15.0 预期不再支持 armv7 以外的 32 位平台；armv6、i386、powerpc 已弃用并将移除；64 位系统仍可运行旧 32 位二进制。",
    "B 段把边界从“已发生”推到“已预告”：14.x 期内的边界不只是当下清单，还包含对 15.0 的前瞻声明。",
    "thesis 说“14.x 的结束支持范围划定平台集合边界”——两段都支持：A 是已执行的收敛，B 是预告的收敛。",
    "但 thesis 的后半“边界由档位表呈示”需要分辨：本节的直接史料是发行说明的条目，不是档位表本身；档位表是这些条目的整理形态。",
    "换句话说，档位表是派生物，发行说明与提交才是原始留痕；把边界归给档位表，是把整理结果当成了证据本身。",
    "再看 A 段的排序：armv6 停供与 MIPS 移除并列，说明边界收缩既可按平台（armv6）也可按架构（MIPS）实施，二者不互斥。",
    "riscv64sf 的处理更细：它不是整个架构退役，而是“软浮点变体”退役，标准 riscv64 继续——边界可以画在变体层。",
    "13-STABLE 保留一句也值得记：移除不等于立即断供，旧分支的支持窗口构成缓冲；这一点与 14.3.3 的“公告与缓冲”直接相关。",
    "B 段末尾的兼容路径同样重要：平台退出后，64 位系统仍可运行旧 32 位二进制；支持集合收窄，运行能力并未同步归零。",
    "与 14.1.2 的分工：本节记“哪些平台进出”，14.1.2 记“留下者处在什么档位”。",
    "与 13.6.x 的呼应：MIPS 的窗口在 13.x 收束，14.0 完成移除；两章合看才是完整周期。",
    "与 14.3.x 的呼应：退出不影响主体连续性，靠的正是 A／B 两段里的缓冲条款与兼容路径。",
    "限度：两段均为发行说明表述，不含平台用户规模；不能据以推断移除的“代表性”。",
    "小结：14.x 的平台边界由发行说明逐项点名——停供、移除、退役三类动作外加缓冲与兼容两条兜底；档位表是其整理形态，不是原始证据。",
]

P2 = [
    "14.1.2 接着问：收敛之后，留下的平台处在什么档位。14.0 的“未来发行”段把答案写得很直白。",
    "引文 A：预期在 15.0 与 stable/15 中将 armv7 作为 Tier 2 架构支持，但也预计 armv7 可能在 16.0 移除；15.x 与 16.x 的状态将在 15.0 发行时更新。",
    "引文 B：全部 32 位平台均属 Tier-2 或 Tier-3，单个 port 的支持预期随上游弃用 32 位平台而退化。",
    "A 段给的是档位安排：armv7 以二级进入，且附带退出预告；B 段给的是档位现实：32 位整体处在二三级。",
    "thesis 说“收敛后档位以一级与二级两层为主，多层扩张终止”——支持在前半：本卷所见档位表述集中于 Tier 2 及其以下。",
    "但 thesis 的“两层”是简化：原文出现 Tier-2 与 Tier-3 两个次级档位，且一级平台并未在引文中出现。所以严格说，史料支持的是“次级档位为主”，而非“恰好两层”。",
    "这一点应在辨析里写清：档位数量的表述是编纂概括，史料只给具体档位标签。",
    "“多层扩张终止”的判断也要分层看：档位种类未必减少，但新增平台不再配套新增档位，扩 terminus 落在准入环节。",
    "A 段的退出预告很关键：二级档位不是长期承诺，armv7 自身带 16.0 可能移除的预告；档位与寿命是两件事。",
    "B 段把档位的实际强度写实：Tier-2／Tier-3 的平台，其 port 支持随上游弃用而退化；档位标签相同，支持质量不同。",
    "对维护者，这意味着档位表要用两列读：档位（名义）与生态（实际）；只看前者会高估支持。",
    "对用户，二级档位意味着可用但需自担风险；升级路径与 port 可用性要单独核实。",
    "与 14.1.1 的分工：14.1.1 记进出名单，本节记留下者的档位与强度。",
    "与 14.1.3 的呼应：扩张终止的制度标记是发行说明本身，本节记档位安排，14.1.3 记制度层面。",
    "与 15.x 章的呼应：armv7 的去留要到 15.0 发行时才更新，本节只能记到 14.x 期的预告为止。",
    "限度：引文只覆盖 32 位平台的档位表述，一级平台的档位安排无文本依据；本节不作一级档位的推断。",
    "小结：收敛后的档位以次级为主且带退出预告；档位标签与实际生态强度须分两列读，“两层”是编纂概括而非史料原话。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b054）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.1-从多架构扩张转向有限而稳定的平台集合"


def write(name, sub, thesis, note, paras, qa, qb, ba, bb):
    p = BASE + "\\" + name
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.1\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + name.split("-", 1)[1].replace(".md", "") + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block("CL-RM-%d" % cmin, ba) + "\n" + block("CL-RM-%d" % (cmin + 1), bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", name, len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write("14.1.1-平台集合的收敛上限.md", "14.1.1", "14.x 的结束支持范围划定平台集合边界，边界由档位表呈示。",
      "2026-12-09 g6-b054 以 14.0 注记（ref 11502，L3）填充；边界以发行说明条目留痕，档位表为整理形态",
      P1, q1, q2, "14.0 说明记：armv6 停供、MIPS 移除（13-STABLE 保留至生命期结束）、riscv64sf 退役。",
      "14.0 说明记：15.0 预期不再支持 armv7 以外 32 位平台；armv6／i386／powerpc 弃用并移除。")
write("14.1.2-收敛后的支持档位.md", "14.1.2", "收敛后档位以一级与二级两层为主，多层扩张终止。",
      "2026-12-09 g6-b054 以 14.0 注记（ref 11502，L3）填充；档位标签与生态强度分两列读",
      P2, q3, q4, "14.0 说明记：armv7 以 Tier 2 进入 15.0，预告可能 16.0 移除。",
      "14.0 说明记：全部 32 位平台属 Tier-2／Tier-3，port 支持随上游弃用退化。")

c.close()
r.close()