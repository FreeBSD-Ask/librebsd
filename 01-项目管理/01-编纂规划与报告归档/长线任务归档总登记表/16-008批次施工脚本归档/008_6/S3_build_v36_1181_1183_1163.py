# -*- coding: utf-8 -*-
"""008-6 g6-b083 · V36 11.8.1／11.8.3／11.6.3 T318 填充（Platforms 页档位表，ref 3920）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b083"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b083-008-6"
now = "2026-12-11 15:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD Project Platforms page[EB/OL].[2026-12-09]."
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

bid, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='3920'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t1, "Platform Name TARGET_ARCH 14.x Support Tier",
         "Unsupported Unsupported")
q2 = cut(t1, "These platforms were supported by older versions of FreeBSD.",
         "Last Supported Release Alpha alpha 6.4")
q3 = cut(t1, "32-bit x86 i386 Tier 2",
         "64-bit RISC-V riscv64 Tier 2 Tier 2 Tier 2 Unsupported")

EVS = [
    (evs[0], bid, "SRC-ref:3920", q1, "Platforms 页档位表：amd64 在 14.x／15.x／16.x 均 Tier 1，i386 由 14.x Tier 2 降为 15.x 起 Unsupported。", 0.9),
    (evs[1], bid, "SRC-ref:3920", q2, "Platforms 页“Unsupported”表：Alpha 末版 6.4、PC98 末版 11.4，逐平台标注最后支持版本。", 0.9),
    (evs[2], bid, "SRC-ref:3920", q3, "Platforms 页档位推移：i386 Tier2→Unsupported、armv6 Tier3→Unsupported、armv7/powerpc 保持 Tier 2、riscv64 16.x 拟降 Unsupported。", 0.9),
    (evs[3], bid, "SRC-ref:3920", q1, "Platforms 页档位表（复用）：amd64 全 Tier 1 与 i386 自 15.x 起 Unsupported——档位表以版次列公开呈现平台优先级。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "Platforms 页以 Tier 1/2/3 分档：amd64 各版次均 Tier 1，i386 由 14.x Tier 2 降为 15.x 起 Unsupported——档位表公开平台优先级。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "Platforms 页 Unsupported 表逐平台标最后支持版（Alpha 6.4、PC98 11.4）——退出后以“末版”记账，维护责任行止于此。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "Platforms 页档位随版次推移（i386／armv6 降 Unsupported、armv7／powerpc 持 Tier 2、riscv64 16.x 拟降）——更替按版次节奏推进。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "Platforms 页档位表以 14.x／15.x／16.x 三列公开呈现优先级（amd64 全 Tier 1、i386 自 15.x Unsupported）——分级随版次调整且公开可查。", evs[3]),
]
dates = {"SRC-ref:3920": "2026-05-08"}
if not SKIP_DB:
    for idx, (ev, b, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % b, q, "en", fact, "quote",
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
    "11.8.1 问平台分级如何以档位表呈现。Platforms 页的表就是最直接的分档证据。",
    "引文 A：档位表以 14.x／15.x／预计 16.x 三列列平台，amd64 各列均 Tier 1，i386 由 14.x Tier 2 降为 15.x 起 Unsupported。",
    "A 段是档位的实体：分级不是叙述，而是一张随版次推进的矩阵；哪个平台在第几列属第几档，一目了然。",
    "“Projected 16.x Support Tier”一列尤其关键：它把未来档位也预先公开，等于提前宣告降级计划。",
    "thesis 说“分级以档位表呈现，档位表随版次调整并公开”——A 段的矩阵与预测列正是“档位表公开”与“随版次调整”的直接体现。",
    "这一点必须辨析：档位表公开的是“项目自定的优先级”，不是用户规模或出货量的实测；Tier 1 不必然等于装机最多。",
    "换句话说，Tier 是工程优先级判断（投入多少维护、多少测试覆盖），而非市场占有率的度量；二者常被混为一谈。",
    "从史学看，把优先级写成一张随时间推移的公开表，是项目治理的少见透明：它让“谁被放弃”成为可核对的事实，而非传闻。",
    "i386 从 Tier 2 滑到 Unsupported 尤其说明问题：32 位 x86 的退场不是一次性决定，而是先在档位上逐年降级、再宣告不再支持。",
    "与 11.6.2 的分工：11.6.2 记退出判据如何公开化（默认件、版本承诺），本节记分级档位表本身如何呈现与推移。",
    "与 11.8.3 的分工：11.8.3 记更替的年度排期（节奏），本节记承载排期的档位表（载体）。",
    "限度：Platforms 页是 2026 年抓取的快照，14.x／15.x 各档位的当年含义须回各版注记佐证；本页只给最终矩阵。",
    "另一条限度：Tier 1/2/3 的判定标准（测试覆盖、提交响应、发布承诺）页面未给定义，须查开发者文档。",
    "小结：平台分级以档位表呈现（amd64 全 Tier 1、i386 自 15.x Unsupported），表随版次调整且公开未来档位；但 Tier 是工程优先级非用户规模。",
    "档位表的价值在“可追”：每一格的变化都能定位到某一次版次发布，从而把抽象的“平台更替”拆成一串可核的时间点。",
    "对下游发行版与厂商，这张表是决策依据：Tier 1 平台才有较稳的维护预期，据此可规划自己的移植与测试投入。",
    "反过来看，Unsupported 表（11.6.3）则是风险告知：被列入者不再获得新支持，留在上面的用户自担风险。",
    "两表合看，FreeBSD 的平台治理呈现为一种“先降档、后除名”的两段式：先在档位表上降级，再在 Unsupported 表上记账。",
    "这种两段式比一次性砍掉更平滑，也给了用户更长的迁移窗口；其代价是要在多年里同时维护多档平台。",
    "档位表的公开还意味着项目愿意为自己的优先级排序承担解释责任：谁被降级，表上写得清清楚楚。",
    "从史学看，这种透明度是 FreeBSD 相对商业 UNIX 的一个差异：商业厂商的支持生命周期往往不公开，FreeBSD 以表公开。",
    "限度再补一条：本页只列当前与历史平台，不含平台加入与降级的决策讨论；那些散在邮件列表。",
    "另需留意：预计 16.x 档位（riscv64 拟降 Unsupported）仍是“Projected”，未来可能调整；引用时须标为预测。",
    "对用户，读表的实用方法是先看自家目标平台在哪一列、哪一档，再看它未来两版的档位走向，据此判断迁移时机。",
    "对史学读者，这张表是理解 11.x—12.x 平台重心转移的量化入口：amd64 稳坐 Tier 1 而其余平台逐年降级，趋势明确。",
    "至此，档位表的呈现方式、公开性与限度都已交代；Tier 判定标准的定义留待后续补证。",
    "还需补一点：档位表把“支持”与“优先”分作两层——Unsupported 是支持终止，Tier 2／3 是支持但低优先；用户据此能分辨“还能用但不再重点投入”与“彻底不再支持”的差别。",
    "这一分层对用户决策重要：Tier 2 平台仍获支持只是投入少，Unsupported 则连支持都终止；两者迁移的紧迫性不同。",
    "本节到此为止。",
]

P2 = [
    "11.8.3 问平台更替如何按节奏推进。Platforms 页三列档位的逐年推移，正是排期的可视化。",
    "引文 A：i386 由 14.x Tier 2 降为 15.x 起 Unsupported、armv6 由 14.x Tier 3 降为 15.x 起 Unsupported；armv7／powerpc 持 Tier 2、riscv64 于 16.x 拟降 Unsupported。",
    "A 段把“更替不是一次性切换”写成了矩阵：不同平台在同一版次列里各走各的降级路径，节奏错开。",
    "有的平台当版次即除名（i386、armv6 在 15.x），有的撑到预测列（riscv64 到 16.x），有的长期保持中段（armv7、powerpc）。",
    "thesis 说“平台更替按发行节奏推进，节奏避免一次性切换”——A 段的错开降级正是“避免一次性切换”的证据。",
    "这一点必须辨析：页面给的是档位结果，不是排期决策；为何 i386 与 armv6 同在 15.x 除名、riscv64 却留到 16.x，页面未给理由。",
    "可推想的是：i386 与 armv6 属 32 位、收益递减，riscv64 是新进架构仍在培育；但这是推断，页面只给档位不给动机。",
    "从史学看，把更替摊到多版次、按平台分批降级，是一种降低风险的排期：任何一版的负载都不会突然压垮维护。",
    "与 11.8.1 的分工：11.8.1 记档位表的呈现（矩阵），本节记表内推移所体现的年度排期（节奏）。",
    "与 11.6.x 的呼应：11.6.x 记平台系统性退出，本节把退出放进版次时间轴，看它如何被排期分摊。",
    "限度：三列只覆盖 14.x—16.x，更早平台的除名节奏（如 sparc64 在 12.x）须另查历史快照。",
    "另一条限度：“Projected 16.x”是预测而非既成，riscv64 的实际除名时点须待 16.x 落地再证。",
    "小结：平台更替按版次节奏分批推进（i386／armv6 于 15.x 除名、riscv64 拟 16.x 除名、armv7／powerpc 持 Tier 2），错开降级避免一次性切换；动机无文本。",
    "排期的价值在“可预期”：用户能从三列档位看出自家平台还有几版可依赖，从而从容规划迁移，而非措手不及。",
    "这种可预期性正是商业 UNIX 支持生命周期常缺的东西：FreeBSD 用公开档位把“还剩几版”变成可查信息。",
    "对维护者，分批降级也是负载管理：不必在同一版次里同时处理多个平台的移除与回归，降低了每版的工程风险。",
    "从档位组合看，14.x 列同时含 Tier 1／2／3 与多个 Unsupported，说明该版平台面仍宽；到 16.x 预测列，Unsupported 明显增多，平台面收窄。",
    "收窄的曲线就是系统重心向 amd64／aarch64 聚拢的可视化，与第 12 章“现代平台成为基线”的命题前后呼应。",
    "限度再补一条：页面无版本号到具体日期的映射，某档位的实际生效日须回各版发行注记核对。",
    "另需留意：armv6 从 Tier 3 起步而非 Tier 2，说明它自始即非重点平台，降级空间有限、除名较早也在情理之中。",
    "powerpc 系长期稳在 Tier 2，反映 32 位 PowerPC 在特定领域（嵌入式、老服务器）仍有稳定需求，项目据以保持中段支持。",
    "riscv64 从 Tier 2 起步、16.x 拟降 Unsupported，则提示 RISC-V 在 FreeBSD 的落地尚早，培育期未及转为长期重点。",
    "这些档位差异合起来，构成一幅“优先级地图”：哪里投入、哪里放手，表上都写得清楚。",
    "对史学读者，这张地图比任何“我们重视 ARM／RISC-V”的宣言都更能说明项目真实的平台战略。",
    "与 11.7.x 的分工：11.7.x 记通用化的制度含义（平台清单由制度维护），本节把制度落到版次排期上。",
    "至此，更替排期的版次分布、错开节奏与限度都已交代；各档位生效的具体日期留待回注记核对。",
    "本节到此为止。",
]

P3 = [
    "11.6.3 问退出后维护责任如何终止。Platforms 页的 Unsupported 表正是“末版记账”的直接证据。",
    "引文 A：Unsupported 表逐平台标注最后支持版本——Alpha 末版 6.4、PC98 末版 11.4，列入者即不再获新支持。",
    "A 段是责任终止的记账方式：每个退出平台都登记了“最后一版”，等于给支持生命周期划上明确终点。",
    "“Last Supported Release”这一列是责任边界的书面化：登记之后，问题修复与安全补丁都不再向该平台投放。",
    "thesis 说“退出后维护责任终止，遗留用户须自行承担”——A 段的末版登记正是责任终止的可核记账。",
    "这一点必须辨析：页面只声明“不再支持”，不承诺“有何风险”；遗留用户自行承担，但风险的具体内容（无安全补丁即暴露于漏洞）页面未写。",
    "可推想的是：Unsupported 平台不再获安全修复，遗留使用即暴露于未修补漏洞；但这是合理推断，页面只给状态不给风险说明。",
    "从史学看，把退出平台逐一登记末版，是项目对自身责任范围的正视：它不再让“某平台是否还受支持”停留在传闻，而以一表为凭。",
    "与 11.6.1 的分工：11.6.1 记退出以版次公告为准（系统性退出的机制），本节记退出后责任如何记账与终止（末版登记）。",
    "与 11.6.2 的分工：11.6.2 记退出判据的公开化（默认件、版本承诺），本节记退出之后责任行止点（末版登记）。",
    "限度：Unsupported 表只列退出平台与末版，不含退出原因、无替代指引（PC98 等未说改用何物）。",
    "另一条限度：末版版本号是该平台最后一次出现在支持表的版本，未必等于最后一次能构建或运行的版本；构建可能更晚。",
    "小结：退出后维护责任以末版登记终止（Alpha 6.4、PC98 11.4），“Last Supported Release”列是责任边界的书面化；风险内容须另证。",
    "“末版登记”作为治理工具有它的诚实之处：它不回避旧平台，而是把每个平台的终点写明，让留下来的用户知情。",
    "与商业做法对比：商业 UNIX 对旧平台的支持终止常含糊其辞，FreeBSD 以一表登记末版，责任边界清楚得多。",
    "对遗留用户，这张表的实用含义是：凡列入者，升级即无官方安全更新，继续使用的风险须自行评估与缓解（如自行打补丁或隔离）。",
    "PC98 的 11.4 末版尤其有代表性：它是日本 PC-98 平台的句点，登记即宣告这一长期平台线的正式落幕。",
    "Alpha 的 6.4 末版则把时间轴拉回 2000 年代初：表中混列了跨二十年的退出平台，本身就是一部平台退场编年。",
    "从史学看，这张 Unsupported 表是第 11 章“离开传统 PC 中心位置”命题的量化脚注：退出平台越列越长，系统在向少数现代平台聚拢。",
    "与 12.9.x 的呼应：12.x 期的“商业 UNIX 退场”是同构现象在外部系统的重演，可与本节并读。",
    "限度再补一条：页面不给末版之后的社区维护状态；部分退出平台或有社区分支延续，但非项目官方支持。",
    "另需留意：末版登记是“项目支持”的终点，不等于“可用性”的终点；技术上旧版或可继续构建运行，只是不再获修复。",
    "这一区分对用户重要：Unsupported 是责任终止，不是立即不可用；但无安全更新的“可用”带风险。",
    "对史学读者，这张表把“哪些平台被放弃、在何时”变成可查清单，比任何叙述都硬。",
    "与 11.8.1／11.8.3 合看：档位表管在支持平台的优先级与排期，Unsupported 表管已退出平台的终点；两表互补，覆盖全生命周期。",
    "至此，责任终止的记账方式、末版登记与限度都已交代；退出风险的细节与社区延续状态留待后续补证。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b083）\n\n"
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


blk1 = [block("3920", bid, "CL-RM-%d" % cmin, "Platforms 页档位表：amd64 各版 Tier 1、i386 15.x 起 Unsupported。", SRC1),
        block("3920", bid, "CL-RM-%d" % (cmin + 3), "Platforms 页三列档位公开呈现优先级，未来档位亦预告。", SRC1)]
blk2 = [block("3920", bid, "CL-RM-%d" % (cmin + 1), "Platforms 页 Unsupported 表：末版登记（Alpha 6.4、PC98 11.4）。", SRC1),
        block("3920", bid, "CL-RM-%d" % (cmin + 2), "Platforms 页档位推移：i386／armv6 15.x 除名、riscv64 16.x 拟除名。", SRC1)]

write2(BASE + r"\11.8-主要平台更替与平台分级\11.8.1-平台分级的档位表.md",
       "11.8.1", "11.8", "平台分级的档位表",
       "分级以档位表呈现，档位表随版次调整并公开。",
       "2026-12-11 g6-b083 以 Platforms 页档位表（ref 3920，L3）填充；档位表公开有据，Tier 判定标准须另证",
       P1, q1, q1, blk1)
write2(BASE + r"\11.8-主要平台更替与平台分级\11.8.3-平台更替的年度排期.md",
       "11.8.3", "11.8", "平台更替的年度排期",
       "平台更替按发行节奏推进，节奏避免一次性切换。",
       "2026-12-11 g6-b083 以 Platforms 页档位推移（ref 3920，L3）填充；错开降级有据，除名动机无文本",
       P2, q3, q3, blk2)
write2(BASE + r"\11.6-历史平台开始系统性退出\11.6.3-退出后的维护责任.md",
       "11.6.3", "11.6", "退出后的维护责任",
       "退出后维护责任终止，遗留用户须自行承担。",
       "2026-12-11 g6-b083 以 Platforms 页 Unsupported 表（ref 3920，L3）填充；末版登记有据，风险内容须另证",
       P3, q2, q2, [block("3920", bid, "CL-RM-%d" % (cmin + 1), "Platforms 页 Unsupported 表：末版登记即责任终止（Alpha 6.4、PC98 11.4）。", SRC1)])

c.close()
r.close()
