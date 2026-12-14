# -*- coding: utf-8 -*-
"""008-6 g6-b084 · V36 11.3.1／11.7.1 T318 填充（11.0 注记 EFI loader／mkimg／arm64 段，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b084"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b084-008-6"
now = "2026-12-11 16:00:00"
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


q1 = cut(t1, "The mkimg(1) utility has been updated to support the MBR EFI partition type.",
         "(Sponsored by The FreeBSD Foundation)")
q2 = cut(t1, "Support for bzipfs has been added to the EFI loader.",
         "(r279950)")
q3 = cut(t1, "Initial support for the ARM AArch64 architecture has been added.",
         "(Sponsored by The FreeBSD Foundation)")
q4 = cut(t1, "Initial SMP support has been added to the FreeBSD/arm64 port.",
         "(Sponsored by The FreeBSD Foundation)")

EVS = [
    (evs[0], b1, "SRC-ref:11498", q1, "11.0 说明记：mkimg(1) 更新以支持 MBR EFI 分区类型，EFI 引导的镜像构建链具备分区能力。", 0.9),
    (evs[1], b1, "SRC-ref:11498", q2, "11.0 说明记：EFI loader 新增 bzipfs 支持，EFI 引导可挂载压缩文件系统。", 0.9),
    (evs[2], b1, "SRC-ref:11498", q3, "11.0 说明记：新增对 ARM AArch64 架构的初始支持，arm64 成为新的平台方向。", 0.9),
    (evs[3], b1, "SRC-ref:11498", q4, "11.0 说明记：FreeBSD/arm64 移植新增初始 SMP 支持，arm64 具备多核运行能力。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "11.0 说明记 mkimg(1) 支持 MBR EFI 分区类型——EFI 引导镜像的构建链在 11.0 期补齐分区能力，引导成熟度提升。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "11.0 说明记 EFI loader 新增 bzipfs——EFI 引导从早期单一路径扩展到可挂压缩文件系统，引导链能力增厚。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "11.0 说明记新增 ARM AArch64 初始支持——系统平台清单由 x86 扩向 arm64，“多平台”从口号变为发行件。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "11.0 说明记 FreeBSD/arm64 新增初始 SMP——新平台不仅可启动，还可多核运行，平台成熟度有实质推进。", evs[3]),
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
    "11.3.1 问 UEFI 自引入到成熟经过哪些步骤。11.0 说明给出的两条落在引导链的能力补齐上。",
    "引文 A：mkimg(1) 更新以支持 MBR EFI 分区类型。",
    "A 段是引导链的分区环节：EFI 引导要求特定的分区类型，mkimg 支持它，意味着构建端能产出可 EFI 引导的镜像。",
    "引文 B：EFI loader 新增 bzipfs 支持。",
    "B 段是引导链的挂载环节：EFI loader 能挂压缩文件系统，引导路径从单一扩展到更厚的能力面。",
    "thesis 说“UEFI 自 10.1 引入，至 11.x 才具备成熟引导能力”——两条都支持“11.x 期引导能力在补齐”，但“自 10.1 引入”这一点，本节引文没有直接文本。",
    "这一点必须辨析：10.1 引入 UEFI 的时点，须回 10.1 注记或提交史核实；本节只有 11.0 期能力补齐的证据，不能倒推引入时点。",
    "可说的是“成熟度”的形态：分区类型、压缩挂载、签名工具（11.3.2）等环节逐个补齐，才是“成熟”的实质。",
    "单看一条都像小改动，合起来才是引导链的完整化：没有分区、没有压缩挂载、没有签名，EFI 引导就只是能启动而已。",
    "从史学看，这种“逐个补齐环节”的写法比“UEFI 已成熟”的宣告更可信：每一步都有提交号，可逐条核。",
    "与 11.3.2 的分工：11.3.2 记签名环节（uefisign），本节记分区与挂载环节；三者合起来才是引导链全貌。",
    "与 11.3.3 的分工：11.3.3 记固件更替的过渡账（双路径并存），本节记新路径自身的能力补齐。",
    "限度：A 段只说支持 MBR EFI 分区类型，不含 GPT 或其它分区方案；全貌须并读 mkimg 手册。",
    "另一条限度：B 段的 bzipfs 是压缩挂载的一种，gzip／zstd 等是否也已支持，两段未说。",
    "小结：11.x 期 EFI 引导链在分区（mkimg MBR EFI）与挂载（bzipfs）两环节补齐，成熟度提升；“自 10.1 引入”须另证。",
    "这几步的意义在“闭环”：引导要能完成，分区、文件系统、签名缺一不可；每补一环，整链才更接近可用。",
    "对安装工程，mkimg 支持 EFI 分区意味着发行镜像可直接做 EFI 引导，不必依赖外部工具链补分区。",
    "EFI loader 支持 bzipfs 则降低了引导镜像的体积门槛：压缩挂载让有限固件空间也能容纳更完整的引导环境。",
    "从工程顺序看，先补分区（能做出镜像）、再补挂载（镜像更实用）、后补签名（可安全引导），是合理的推进次序。",
    "11.0 说明把这几条散在不同小节（Installation、Boot Loader），编纂时须跨节拼接才能看出“引导链成熟”的整体。",
    "这正是史料处理的难点：公告按主题分节，历史却按时间与因果串联；编纂者的工作是重排而非照抄。",
    "限度再补一条：两条都是“新增支持”的正向记录，不含此前版本的缺失与 bug；引导链的曲折须查 errata。",
    "另需留意：EFI 引导的成熟还依赖固件与硬件的配合，软件侧补齐只是必要条件之一。",
    "对史学读者，“引导链逐个补齐”比“UEFI 成熟”更能说明 11.x 期的实际：成熟是若干小步累积，不是一次跃迁。",
    "与 11.7.1 的呼应：平台扩展（arm64）同样依赖引导链；EFI 引导成熟为 arm64 上机铺了路。",
    "至此，引导链两环节的补齐与限度都已交代；引入时点与签名环节留待 11.3.2／11.3.1 补证。",
    "再补一层：EFI 引导与 BIOS 引导的根本差别在“固件即迷你操作系统”——EFI 有文件系统、有驱动模型、有可执行镜像格式，因此 mkimg 与 bzipfs 这类能力才有意义。",
    "这也解释了为何 EFI 引导的成熟要绕这么多环节：它不是重写一段汇编，而是围绕一套新固件的接口逐项适配。",
    "从可比的角度看，同期 Linux 发行版也在补 EFI 引导链，FreeBSD 的补齐节奏与之并行而非独有；开放标准让各家都在同一批接口上做功课。",
    "本节的边界因此可以说得更清：它记的是 FreeBSD 一侧的能力补齐，不比较各家快慢，只标出 11.x 期的完成度。",
    "本节到此为止。",
]

P2 = [
    "11.7.1 问多平台操作如何成型。11.0 说明的两条落在 arm64 上。",
    "引文 A：新增对 ARM AArch64 架构的初始支持。",
    "A 段是平台清单的扩展：arm64 从无到有，进入支持的架构之列；“多平台”由这一条开始有了 arm 的一席。",
    "引文 B：FreeBSD/arm64 移植新增初始 SMP 支持。",
    "B 段是成熟度的推进：新平台不止能启动，还能多核运行；能 SMP 才谈得上“可用”。",
    "thesis 说“11.0 于 2016 年 10 月发行，系统由 PC UNIX 转为通用多平台”——B 支持“平台扩展”，但“2016 年 10 月发行”与“由 PC UNIX 转为通用多平台”的整体判断，两条未直接给。",
    "这一点必须辨析：发行日期不在本节引文内（注记标题为 11.0-RELEASE，日期须查发行公告）；“通用多平台”是编纂总判断，须跨章累计。",
    "可说的具体是：arm64 的初始支持＋SMP 是“多平台”里最新的一块，与既有的 amd64、i386、armv6／armv7、powerpc、sparc64 并列。",
    "“初始支持”这个词也重要：它诚实标注了成熟度——能跑，但未完备；后续版本才逐步补全。",
    "从史学看，用“初始支持＋SMP”两条来记 arm64 的登场，比“支持 arm64”更有信息量：它标明了起点与深度。",
    "与 11.7.2 的分工：11.7.2 记发行件组合如何按平台重排，本节记 arm64 作为新平台的登场。",
    "与 11.7.3 的分工：11.7.3 记通用化的制度含义（平台清单由制度维护），本节记平台扩展的事实。",
    "与 11.8.x 的呼应：arm64 在档位表上是 Tier 1——从初始支持走到 Tier 1，正是“多平台成型”的量化证据。",
    "限度：两条只说 arm64 的初始支持与 SMP，不含性能、驱动覆盖与用户可用性；那些须查后续版本的注记。",
    "另一条限度：“由 PC UNIX 转为通用多平台”是编纂的阶段性判断，须由全书多章（11.7、11.8、12.x）共同支撑，本节只出一块。",
    "小结：arm64 于 11.0 获初始支持并加初始 SMP，“多平台”添入 arm64 一块；发行日期与整体判断须另证。",
    "arm64 登场的背景值得记：ARM 服务器与开发板在此期升温，FreeBSD 以 AArch64 移植跟上，是对硬件趋势的回应。",
    "但“初始”二字也提示风险：早期 arm64 的驱动与工具链不全，实际可用性有限，用户须有心理准备。",
    "SMP 的加入是可用性的关键门槛：单核能启动只是“可引导”，多核才能承载真实负载。",
    "从平台组合看，11.0 期同时支持 32 位与 64 位、x86 与 arm、powerpc 与 sparc64，平台面之宽正是“通用多平台”的底气。",
    "而正是这份宽，催生了 11.8 的档位表：平台多到需要分档管理，才谈得上制度化的多平台操作。",
    "对史学读者，arm64 的“初始支持→SMP→Tier 1”三步，是理解 11.x 期平台重心转移的最佳样本。",
    "限度再补一条：两条都在 arm64 小节，不含其它架构的同版变化（如 powerpc64 PIE 内核）；全貌须跨节汇总。",
    "另需留意：“初始支持”的提交（r280259）与 SMP（r285316）分属不同时点，说明移植是持续推进而非一次完成。",
    "这种渐进的移植节奏本身是史料：它显示项目如何在多平台之间分配有限的人力。",
    "对用户，arm64 的登场意味着多了一种硬件选择；对项目，则意味着多了一份维护负担。",
    "这份负担最终会反映到档位表与退出决策上——11.7 的“成型”与 11.8 的“分级”因此是同一过程的两面。",
    "至此，arm64 登场的事实、深度与限度都已交代；发行日期与整体判断留待跨章补证。",
    "还需补一点：arm64 的登场并非孤立事件，它与同期 ARM 服务器生态的升温、以及 FreeBSD 对“不止 x86”的长期抱负相连。",
    "从 PC UNIX 到通用多平台的转向，不是靠一句宣言完成，而是靠一个又一个架构的纳入与成熟度的累积；arm64 是这条长线在 11.0 期的新刻度。",
    "对史学读者，把“多平台成型”落到 arm64 的初始支持与 SMP 这两个可核事实上，比泛泛的“走向多平台”扎实得多。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b084）\n\n"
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


blk1 = [block("11498", b1, "CL-RM-%d" % cmin, "11.0 说明：mkimg 支持 MBR EFI 分区类型。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 1), "11.0 说明：EFI loader 新增 bzipfs 支持。", SRC1)]
blk2 = [block("11498", b1, "CL-RM-%d" % (cmin + 2), "11.0 说明：新增 ARM AArch64 初始支持。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 3), "11.0 说明：FreeBSD/arm64 新增初始 SMP。", SRC1)]

write2(BASE + r"\11.3-UEFI 启动支持：自 10.1 引入至 11.x 成熟\11.3.1-UEFI 的引入步骤.md",
       "11.3.1", "11.3", "UEFI 的引入步骤",
       "UEFI 自 10.1 引入，至 11.x 才具备成熟引导能力。",
       "2026-12-11 g6-b084 以 11.0 注记（ref 11498，L3）填充；引导链补齐有据，10.1 引入时点须另证",
       P1, q1, q2, blk1)
write2(BASE + r"\11.7-11.x：FreeBSD 从 PC Unix 走向真正的通用多平台操作系统\11.7.1-多平台操作的成型.md",
       "11.7.1", "11.7", "多平台操作的成型",
       "11.0 于 2016 年 10 月发行，系统由 PC UNIX 转为通用多平台。",
       "2026-12-11 g6-b084 以 11.0 注记（ref 11498，L3）填充；arm64 登场有据，发行日期与整体判断须另证",
       P2, q3, q4, blk2)

c.close()
r.close()