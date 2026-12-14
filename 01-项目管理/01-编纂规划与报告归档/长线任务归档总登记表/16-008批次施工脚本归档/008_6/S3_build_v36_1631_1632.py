# -*- coding: utf-8 -*-
"""008-6 g6-b072 · V36 16.3.1／16.3.2 T318 填充（15.0 注记 16.0 待移除清单与 ftpd 移除段，ref 3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b072"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b072-008-6"
now = "2026-12-10 14:00:00"
SRC7 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b7, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t7, "The agp(4) bus driver has been deprecated",
         "planned for removal in FreeBSD 16.0.")
q2 = cut(t7, "syscons(4) has been planned for removal in future releases",
         "notify users to migrate to vt(4) .")
q3 = cut(t7, "The firewire(4) bus and related drivers",
         "The le(4) Ethernet driver has been deprecated and planned for removal in FreeBSD 16.0.")
q4 = cut(t7, "The deprecated ftpd(8) has been removed from the base system.",
         "install the ftp/freebsd-ftpd port.")

EVS = [
    (evs[0], b7, "SRC-ref:3917", q1, "15.0 说明记（Deprecated and Removed Drivers）：agp(4) 总线驱动与 PC 软盘控制器 fdc(4) 及相关工具已弃用，并计划在 FreeBSD 16.0 移除。", 0.9),
    (evs[1], b7, "SRC-ref:3917", q2, "15.0 说明记：syscons(4) 计划在未来的发行中移除，并已在手册页标注弃用，提示用户迁移到 vt(4)。", 0.9),
    (evs[2], b7, "SRC-ref:3917", q3, "15.0 说明记：firewire(4) 总线及相关驱动、le(4) 以太网驱动均已弃用，并计划在 FreeBSD 16.0 移除。", 0.9),
    (evs[3], b7, "SRC-ref:3917", q4, "15.0 说明记：已弃用的 ftpd(8) 已从基本系统移除，仍需者可安装 ftp/freebsd-ftpd port。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 说明以“已弃用并计划 16.0 移除”表述 agp 与 fdc——遗留组件的状态与时限被写入发行说明，甄别口径有正式载体。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 说明记 syscons 计划于未来发行移除但无具体时限，改以手册页标注与迁移提示——有替代品者给指引，无期限者留缓冲，处置分两式。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "15.0 说明记 firewire 与 le 同批计划 16.0 移除——多项退出汇入同一发行周期，批次以版本为单位。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 说明记 ftpd 已在 15.0 移除并给出 port 替代——上一批已完成、下一批在计划中，分批推进的序列可核。", evs[3]),
]
dates = {"SRC-ref:3917": "2025-12-02"}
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
    "16.3.1 问遗留组件以什么标准识别。15.0 说明的弃用清单给了状态与时限的写法。",
    "引文 A：agp(4) 总线驱动与 PC 软盘控制器 fdc(4) 及相关工具已弃用，并计划在 FreeBSD 16.0 移除。",
    "A 段是标准写法：状态（deprecated）＋时限（planned for removal in 16.0）。两项齐备，读者可据此安排迁移。",
    "引文 B：syscons(4) 计划在未来的发行中移除，并已在手册页标注弃用，提示用户迁移到 vt(4)。",
    "B 段是另一式：有替代品（vt(4)）时给迁移指引，但不明说时限；手册页成为提示的载体。",
    "thesis 说“遗留组件以无人维护与无替代两项识别，口径写入发行说明”——A、B 支持“口径写入发行说明”，但“无人维护”的理由在文本中没有出现。",
    "这一点必须辨析：清单只写状态与计划，不写甄别理由；理由是编纂的归纳，不是史料的自述。",
    "从可核性看，agp 与 fdc 属硬件总线与软驱控制器，代际久远；说它们“无人维护”是合理推断，但仍属推断。",
    "syscons 的例子说明第三项标准存在：替代品是否就绪。有 vt(4)，故可弃用；若没有，弃用会更难。",
    "所以甄别标准至少是三条：无人维护、无替代（或替代已就绪）、用户影响可承受；本节引文只能证后两条的表述形式。",
    "发行说明作为口径载体的意义不小：它是对外承诺，写在公开文档里，等于把退出的时序交给用户监督。",
    "对维护者，这种写法也约束自己：一旦写入 planned for removal，就必须在下一版兑现或解释延期。",
    "与 16.3.2 的分工：本节问识别标准，16.3.2 问批次安排；两者合看才是退出制度。",
    "与 15.9.1 的呼应：15.x 的弃用—警告—移除多档状态，在 16.x 继续沿用；本节是其在“未来版本”语境下的表述。",
    "限度：两条引文都不含“无人维护”的字样，也不含评估过程；判断依据须查提交记录与邮件列表。",
    "另一条限度：清单只覆盖驱动与少量系统组件，用户空间程序（如 shar、ftpd）的甄别标准可能不同。",
    "小结：识别标准在文本中以“弃用＋计划移除”与“手册页标注＋迁移提示”两式出现；无人维护的理由属编纂归纳，须另证。",
    "把 agp 与 fdc 放回技术史看：AGP 总线在 2000 年代被 PCIe 取代，软驱更早退出主流；世代久远是“无人维护”的旁证。",
    "但旁证仍不是证据：清单没有写“因无人维护”，读者只能从硬件代际推断；这一层须在辨析里标清。",
    "“计划 16.0 移除”一旦公开就有约束力：版本号写死，延期须在后续说明中交代，口径因此可被外部监督。",
    "syscons 与 vt(4) 的替换史也值得一提：vt 自 10.x 起成为默认控制台，syscons 的存留属兼容；有替代故可弃用。",
    "反例同样重要：若某驱动没有替代，项目通常保留更久；本清单不含反例，这是本节样本的限度。",
    "口径的载体至少三处：发行说明、手册页、提交信息；本节只见前两处，第三处须查 git 记录。",
    "用户影响评估在清单里是缺项：只写状态与时限，不写影响面；读者要自行判断自己的硬件是否受影响。",
    "“弃用”与“移除”的语义差也要守住：弃用是仍可用但警告，移除是不存在；两词在文本中严格区分，不应混用。",
    "与 16.2 的分工：16.2 讲发行集（打包层）的退出，本节讲组件（内容层）的退出；两层退出常被混为一谈。",
    "最后要提醒：标准写在发行说明，不等于标准由发行说明定义；真正的判据在维护者会议与提交里，文本只是对外表达。",
]

P2 = [
    "16.3.2 问退出如何分批。15.0 说明的清单与已完成的移除恰好给出两个批次。",
    "引文 A：firewire(4) 总线及相关驱动、le(4) 以太网驱动均已弃用，并计划在 FreeBSD 16.0 移除。",
    "A 段是“下一批”：多项组件汇入 16.0 一个发行周期，批次以版本号为单位。",
    "引文 B：已弃用的 ftpd(8) 已从基本系统移除，仍需者可安装 ftp/freebsd-ftpd port。",
    "B 段是“上一批”：15.0 已完成移除，并给了替代路径；批次之间的间隔就是用户的迁移窗口。",
    "thesis 说“退出分批推进，批次以发行周期为单位”——A、B 直接支持：16.0 一批在计划，15.0 一批已完成。",
    "但“分批”的排法是否有统一标准，文本没有说明；清单里也没有“为何这几项同批”的解释。",
    "这一点须辨析：同批可能因同类（总线／控制器）、同维护者、同风险等级，也可能只是顺手；史料不足以判定。",
    "从形式看，批次以发行说明的章节汇集：Deprecated and Removed Drivers 一节天然成为“批次表”，读者按节读即可。",
    "已完成的批次还带替代信息（port 名），计划的批次只给目标版本；两者的信息量不同，反映阶段差异。",
    "对用户，分批意味着可预期的迁移节奏：知道某组件计划 16.0 移除，就能在 15.x 周期内安排替换。",
    "对项目，分批的好处是风险分散：一次只动一批，测试面与支持负担都可控。",
    "从史学看，“批次”是比“趋势”更可核的单位：它对应具体版本、具体清单，能被逐年复核。",
    "与 16.3.1 的分工：16.3.1 问标准，本节问节奏；标准决定谁进表，节奏决定何时出表。",
    "与 16.3.3 的关系：退出后的兼容交代是批次的下游；本节只记批次本身。",
    "限度：引文只覆盖两个批次，且都在驱动与基础工具层；更长时段的批次序列须跨版汇总。",
    "另一条限度：“以发行周期为单位”是编纂概括；文本只写目标版本号，未写周期制度。",
    "小结：15.0 完成一批（ftpd 移除＋port 替代）、16.0 计划一批（firewire／le／agp／fdc）；批次以版本汇集，排批标准文本无据。",
    "15.0 这一批的规模不小：除 ftpd 外，shar、telnetd 等也在同期移除；本节只取 ftpd 一项作样本。",
    "16.0 那一批跨了多个类别：总线（firewire／agp）、控制器（fdc）、网卡（le／upgt）、控制台（syscons）。",
    "跨类别同批说明排批不按子系统划分，更像按工作量与风险评估统一安排；这仍是推断。",
    "批次的间隔也值得算：15.0 在 2025-12，16.0 尚未发行；若按年节奏，窗口在一年以上，足够迁移。",
    "发行说明按节排列，天然是一张批次表；研究者不必另建表，按版本读节即可得到序列。",
    "排批的可能逻辑有三种：维护者工作量、风险等级、依赖链顺序；文本未写，三种都可能。",
    "用户的迁移压力分两档：硬期限（16.0）与软提示（syscons 无期限）；两档并存，说明批次并非唯一节奏。",
    "与 ABI 承诺的关系要分清：组件移除改变“有什么”，ABI 承诺管“接口怎样”；两者不在同一层。",
    "从史学看，批次表可作“退出速度”的量化单位：每版移除几项、间隔多久，都能逐年复核。",
    "把两批并读还能看出一件事：已完成的批次信息更全（含 port 替代），计划中的批次信息更少（只有目标版本）。",
    "这种信息不对称是阶段性的：越接近执行，替代方案越明确；读者应据此判断迁移的可行度。",
    "对编纂者，这也是写“未定”的理由：16.0 未发行前，任何关于该批成败的判断都只能是预期。",
    "因此本节把 16.0 一批标为“计划中”，不写成“已退出”；时态差一等，结论的可靠性就差一等。",
    "读者若要跟踪这批的兑现，办法很简单：等 16.0 发行说明的同一节，逐项核对是否如期。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b072）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第16章-FreeBSD 16.x：基本系统重新定义自身（2026–）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 16\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3917", b7, "CL-RM-%d" % cmin, "15.0 说明：agp 与 fdc 弃用、计划 16.0 移除。", SRC7),
        block("3917", b7, "CL-RM-%d" % (cmin + 1), "15.0 说明：syscons 计划移除、手册页提示迁移 vt。", SRC7)]
blk2 = [block("3917", b7, "CL-RM-%d" % (cmin + 2), "15.0 说明：firewire 与 le 计划 16.0 移除。", SRC7),
        block("3917", b7, "CL-RM-%d" % (cmin + 3), "15.0 说明：ftpd 已移除，port 可替代。", SRC7)]

write2(BASE + r"\16.3-基本系统中的历史遗留组件持续退出\16.3.1-遗留组件的甄别标准.md",
       "16.3.1", "16.3", "遗留组件的甄别标准",
       "遗留组件以无人维护与无替代两项识别，口径写入发行说明。",
       "2026-12-10 g6-b072 以 15.0 注记（ref 3917，L3）填充；状态与迁移提示有据，无人维护的理由无据",
       P1, q1, q2, blk1)
write2(BASE + r"\16.3-基本系统中的历史遗留组件持续退出\16.3.2-退出节奏的分批表.md",
       "16.3.2", "16.3", "退出节奏的分批表",
       "退出分批推进，批次以发行周期为单位。",
       "2026-12-10 g6-b072 以 15.0 注记（ref 3917，L3）填充；两批可核，排批标准无据",
       P2, q3, q4, blk2)

c.close()
r.close()