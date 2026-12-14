# -*- coding: utf-8 -*-
"""008-6 g6-b082 · V36 11.2.3／11.6.2 T318 填充（11.0 注记 freebsd-update/mrouted/nve/IPX 段，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b082"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b082-008-6"
now = "2026-12-11 14:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 11.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11498'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t1, "Binary upgrades between RELEASE versions",
         "distributed as a part of an official FreeBSD release.")
q2 = cut(t1, "The mrouted rc(8) script has been removed from the base system.",
         "available from the net/mrouted port. (r275299)")
q3 = cut(t1, "The deprecated nve(4) driver has been removed.",
         "since FreeBSD 7.0. (r261975)")
q4 = cut(t1, "Support for the IPX network transport protocol has been removed,",
         "will not be supported in FreeBSD 11 and later releases. (r263140)")

EVS = [
    (evs[0], b1, "SRC-ref:11498", q1, "11.0 说明记：二进制升级由 freebsd-update(8) 支持，会把未被改动的用户态工具与官方发行版内的 GENERIC 内核一并更新。", 0.9),
    (evs[1], b1, "SRC-ref:11498", q2, "11.0 说明记：mrouted rc(8) 脚本已移出基本系统，等价的 net/mrouted port 提供替代。", 0.9),
    (evs[2], b1, "SRC-ref:11498", q3, "11.0 说明记：已弃用的 nve(4) 驱动被移除，用户改用 nfe(4)，后者自 FreeBSD 7.0 起即为该硬件默认驱动。", 0.9),
    (evs[3], b1, "SRC-ref:11498", q4, "11.0 说明记：IPX 网络传输协议支持被移除，且 FreeBSD 11 及以后版本不再支持。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "11.0 说明记 freebsd-update(8) 在 RELEASE 之间做二进制升级、更新未改动用户态工具与 GENERIC 内核——用户空间连续性以“不改即随版升”的二进制机制维系。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "11.0 说明记 mrouted rc(8) 脚本移出基本系统、由 net/mrouted port 替代——服务连续性不靠留在基本系统，而靠 port 承接，用户空间功能不断。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "11.0 说明记移除弃用 nve(4)、改指 nfe(4)（7.0 起即默认）——退出以“改指默认驱动”公开化，判据落在默认件归属。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "11.0 说明记 IPX 协议移除并宣告 11 及以后不再支持——退出判据公开化为版本档位承诺，划出支持边界。", evs[3]),
]
dates = {"SRC-ref:11498": "2016-10-10"}
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   dates[src], "day", conf, now, now])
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
    "11.2.3 问用户空间如何保持连续。11.0 说明的两条，一条给机制、一条给承接方式。",
    "引文 A：二进制升级由 freebsd-update(8) 支持，会把未被改动的用户态工具与官方发行版内的 GENERIC 内核一并更新。",
    "A 段是连续性的机制：用户不改配置文件，就随版一起升级；连续性的边界落在“未改动”三个字上。",
    "“未改动”是约束也是判据：凡被本地改过的文件，二进制升级不动它，连续性只覆盖原样部分。",
    "这条边界解释了为何连续性能被机器维护：freebsd-update 比对的是文件与发行版的差异，而非语义等价。",
    "引文 B：mrouted rc(8) 脚本已移出基本系统，等价的 net/mrouted port 提供替代。",
    "B 段是连续性的另一面：功能离开基本系统，但没有断，由 port 承接；服务的连续性靠生态而非内核树。",
    "thesis 说“用户空间须保持连续，连续性以 ABI 与包格式为约束”——A 支持“连续性有机制”，B 支持“功能以 port 承接”。",
    "但“ABI 与包格式”这一约束，两条引文都没有直接谈：freebsd-update 管的是文件级升级，不是 ABI 兼容承诺。",
    "这一点必须辨析：连续性在这里是“文件未改动即随版升”，不是“接口永远兼容”；ABI 稳定须另查 libc 与内核接口政策。",
    "mrouted 的移出也提示：基本系统与 port 的边界在 11.x 期继续移动，连续性越来越多地依赖 port 生态。",
    "从史学看，这两条合起来说明 11.x 的连续性策略：内核树内尽量保持可二进制升级，边缘服务交给 port。",
    "与 11.6.x 的分工：本节记连续性机制（升级与承接），11.6.x 记退出判据（公开化支持档位）。",
    "限度：A 段不含回滚、冲突处理与 errata 分支升级的细节，那要查 freebsd-update(8) 手册。",
    "另一条限度：B 段只说“等价脚本可用”，等价到什么程度（配置、版本）须查 net/mrouted port。",
    "小结：用户空间连续性以 freebsd-update 的二进制机制维系（未改动即随版升），mrouted 等功能由 port 承接；ABI 约束须另证。",
    "“未改动即随版升”值得再想一层：它把连续性建立在“用户少改配置”的默契上，而非强制兼容。",
    "这种默契有代价：需要改配置的用户，升级时要自行处理差异；连续性的红利主要归保持原样者。",
    "从工程学看，这是务实的取舍：不承诺无限兼容，而是把可自动升级的范围划清楚。",
    "mrouted 移出的选择也说明边界划分：多播路由不是每个站点的刚需，放进 port 让有需要者自取，减轻基本系统负担。",
    "与 FreeBSD 的 ports 传统一致：基本系统保最小可用，增值功能走 port；11.x 只是把这条线又往前推了一格。",
    "对运维者，可操作的含义是：升级前用 freebsd-update fetch 预演，看哪些文件被判定“已改动”，据此规划手动合并。",
    "这也是连续性从口号变成流程的地方：判据具体到了文件差异比对，运维可据此预判升级工作量。",
    "限度再补一条：两条都是 RELEASE 说明，快照分支与安全分支升级的差别未展开。",
    "另一条限度：A 段的“官方发行版内 GENERIC 内核”排除了自定义内核，自建内核者不走这条升级路径。",
    "自建内核的用户，二进制升级只升用户态，内核要重编；连续性对他们是部分的。",
    "这一点常被忽略：连续性的覆盖面取决于内核是否 GENERIC，文档读者须看清前提。",
    "从史学看，freebsd-update 的出现本身是里程碑：它把“升级”从源码编译的体力活变成一条命令。",
    "而这条命令能成立的根基，正是“未改动即随版升”的文件级连续性设计。",
    "mrouted 的 port 承接则显示：连续性不只靠留在树内，也靠移出后仍有等价物可用。",
    "两条合看，11.x 的连续性是一种分层设计：核心走二进制升级、边缘走 port；两层各有判据。",
    "对史学读者，这种分层比“保持连续”的笼统说法更能说明升级在 11.x 期实际如何运转。",
    "ABI 与包格式虽未被两段直接言及，却是这套设计的底层假设，须回查政策文件再补。",
    "至此，连续性机制与承接方式都已交代；ABI 约束的独立证据留待后续批次补证。",
    "本节到此为止。",
]

P2 = [
    "11.6.2 问退出判据如何公开化。11.0 说明的两条给出两种公开方式。",
    "引文 A：已弃用的 nve(4) 驱动被移除，用户改用 nfe(4)，后者自 FreeBSD 7.0 起即为该硬件默认驱动。",
    "A 段是“改指默认”式的公开：不说弃用理由，只把用户指向已在位多年的默认驱动，判据落在默认件归属。",
    "nfe(4) 自 7.0 起即默认，说明默认驱动先行、弃用驱动随后退场；退出判据在默认件更替时已埋下。",
    "引文 B：IPX 网络传输协议支持被移除，且 FreeBSD 11 及以后版本不再支持。",
    "B 段是“版本档位承诺”式的公开：用版本号划出支持边界，把退出判据写成面向未来的承诺。",
    "“11 及以后不再支持”是少见的明确表态，多数退出只写“本版移除”，这里把后续版本也一并说清。",
    "thesis 说“退出判据公开化为支持档位与用户规模两项”——A 接近支持档位（默认驱动），B 是明确的版本档位承诺。",
    "但“用户规模”这一项，两条都没有触及：没有按装机量或受影响用户数来陈述退出，判据落在技术与版本，而非规模。",
    "这一点必须辨析：11.0 说明公开的是技术判据（默认件、版本边界），不是用户规模判据；二者缺一。",
    "从公开方式看，nve 的退出借力“已有更优选的默认件”，用户几乎无需决策；这是低摩擦退出的样板。",
    "IPX 的退出则借力“协议已边缘化”的共识，用一句版本承诺把边界钉死，减少后续反复。",
    "两种公开方式都避免解释“为何此时退”，只给“改用何物”与“支持到何时”；理由留给读者推断。",
    "从史学看，这种克制有信息量：它暴露项目把退出当作工程决策而非政治表态的取向。",
    "与 11.6.1 的分工：11.6.1 记退出以版次公告为准（系统性退出），本节记判据如何公开化（默认件与版本档位）。",
    "与 11.6.3 的分工：11.6.3 记退出后维护责任终止，本节记退出前的公开判据；一前一后。",
    "限度：A 段不含 nve 被弃用的时间线与弃用公告，那要查更早的版本说明。",
    "另一条限度：B 段的 IPX 移除不含替代协议（如纯 IP）的指引，用户转向须自行判断。",
    "小结：退出判据以两种形态公开——nve 改指已在位的默认驱动（nfe，7.0 起默认）、IPX 以版本承诺划界；用户规模判据缺席。",
    "nve 改指 nfe 的细节值得记：两个驱动都属 NVIDIA nForce MCP 网卡，说明替换发生在同一硬件家族内部。",
    "同一家族内替换，迁移成本最低；用户改一行 if_ 配置即可，不必换硬件。这是退出摩擦最小的情形。",
    "IPX 的退出则跨协议栈：依赖 IPX 的应用（老 Novell 网）须整体迁到 IP，迁移成本远高于换驱动。",
    "两种退出的成本差，解释了为何公开判据也不同：低摩擦者只给替代件，高摩擦者须给版本承诺以安人心。",
    "从判据的“公开化”看，nfe 的“自 7.0 起默认”是把历史当证据：它告诉用户，默认件已被验证多年。",
    "这是一种以时间为背书的公开方式，比列出 benchmark 更有说服力，因为默认本身即长期检验的结果。",
    "IPX 的“11 及以后不再支持”则是以版本为背书：它把退出锚定在版本号上，用户可据此规划。",
    "版本承诺的价值在于可预期：用户知道 11 是 IPX 的最后容身之处，可提前安排迁移而非措手不及。",
    "两者都体现“判据先行”：先定替代或边界，再执行移除，最后公开说明；顺序清楚。",
    "从史学看，退出判据的公开化是项目成熟的标志：早期移除常无预告，11.x 期已能把判据写成正式承诺。",
    "这也降低了分叉风险：判据公开，第三方（如衍生发行版）可据此同步自己的支持策略。",
    "限度再补一条：两条都是单一事件，退出判据是否一贯（每次移除都有公开判据）须跨版统计。",
    "另一条限度：nve/IPX 之外还有大量移除项（如 texinfo、SSHv1），它们的公开判据未必同样规范。",
    "若要立“退出判据公开化”的总判断，须把 11.x 各版的移除条目逐条比对是否都给了替代或边界。",
    "从公开程度看，IPX 的版本承诺比 nve 的默认件指引更进一步：前者划定时间边界，后者只给空间替代。",
    "两者互补，构成退出判据的两个维度：换到何处（nfe）、支持到何时（11 及以后）。",
    "对用户而言，两个维度缺一不可：只给替代件而不给时间边界，用户不知何时必须迁；反之亦然。",
    "11.0 说明在这两条上恰好各给一项，虽是样本而非制度，已能看出判据公开化的自觉。",
    "对史学读者，这种自觉比任何单项移除都更能说明 11.x 期项目治理的成熟。",
    "用户规模判据的缺席，也提示公开化的限度：项目公开的是技术决定，而非市场需求调查。",
    "这符合开源项目的常态：不以市场数据为依据，而以技术判断与默认件为凭。",
    "要补“用户规模”维度，须另找邮件列表或开发者讨论中的装机量陈述，本节语料内暂无。",
    "至此，两种公开判据与它们各自的限度都已交代；用户规模维度留待后续补证或存疑登记。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b082）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 11\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11498", b1, "CL-RM-%d" % cmin, "11.0 说明：freebsd-update 二进制升级更新未改动用户态工具与 GENERIC 内核。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 1), "11.0 说明：mrouted rc(8) 移出基本系统，net/mrouted port 承接。", SRC1)]
blk2 = [block("11498", b1, "CL-RM-%d" % (cmin + 2), "11.0 说明：弃用 nve(4) 移除、改指 nfe(4)（7.0 起默认）。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 3), "11.0 说明：IPX 协议移除，11 及以后不再支持。", SRC1)]

write2(BASE + r"\11.2-新架构要求重新思考启动、设备与用户空间连续性\11.2.3-用户空间的连续性保障.md",
       "11.2.3", "11.2", "用户空间的连续性保障",
       "用户空间须保持连续，连续性以 ABI 与包格式为约束。",
       "2026-12-11 g6-b082 以 11.0 注记（ref 11498，L3）填充；升级机制与 port 承接有据，ABI 约束须另证",
       P1, q1, q2, blk1)
write2(BASE + r"\11.6-历史平台开始系统性退出\11.6.2-退出判据的公开化.md",
       "11.6.2", "11.6", "退出判据的公开化",
       "退出判据公开化为支持档位与用户规模两项。",
       "2026-12-11 g6-b082 以 11.0 注记（ref 11498，L3）填充；默认件与版本档位有据，用户规模维度缺席",
       P2, q3, q4, blk2)

c.close()
r.close()
