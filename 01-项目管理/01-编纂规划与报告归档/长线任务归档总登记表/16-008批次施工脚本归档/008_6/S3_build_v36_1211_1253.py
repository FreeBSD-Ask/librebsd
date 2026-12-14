# -*- coding: utf-8 -*-
"""008-6 g6-b070 · V36 12.1.1／12.5.3 T318 填充（12.2 注记 32 位／powerpc64 段＋12.1／12.0 注记引导链段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b070"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b070-008-6"
now = "2026-12-10 12:00:00"
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC1 = "FreeBSD PROJECT. FreeBSD 12.1-RELEASE release notes[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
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

b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()
b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11513'").fetchone()
b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t2, "The mps(4) driver has been removed from the 32-bit GENERIC kernel configuration.",
         "[r352741]")
q2 = cut(t2, "The ixl(4) driver has now been enabled by default for FreeBSD/powerpc64.", "[r363712]")
q3 = cut(t1, "The loader(8) has been update to allow booting from ZFS datasets with the large_dnode feature flag enabled.",
         "[r342683]")
q4 = cut(t0, "The lua loader(8) has been updated to detect a list of installed kernels to boot.",
         "[r329501] (Sponsored by Dell EMC Isilon)")

EVS = [
    (evs[0], b2, "SRC-ref:11514", q1, "12.2 说明记：mps(4) 驱动已从 32 位 GENERIC 内核配置中移除（r352741）。", 0.9),
    (evs[1], b2, "SRC-ref:11514", q2, "12.2 说明记：ixl(4) 驱动现于 powerpc64 默认启用（r363712）。", 0.9),
    (evs[2], b1, "SRC-ref:11513", q3, "12.1 说明记：loader(8) 更新为可从启用 large_dnode 特性的 ZFS 数据集引导（r342683）。", 0.9),
    (evs[3], b0, "SRC-ref:11499", q4, "12.0 说明记：lua loader(8) 更新为可探测已安装内核清单以便引导（r329501，Dell EMC Isilon 赞助）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.2 说明记 mps(4) 已从 32 位 GENERIC 内核配置移除——32 位平台的默认驱动集开始收缩，32 位作为兼容目标而非主力环境有据。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.2 说明记 ixl(4) 于 powerpc64 默认启用——64 位平台继续增配驱动，平台重心的方向可核。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.1 说明记 loader(8) 可从启用 large_dnode 的 ZFS 数据集引导——引导链能读取新版 ZFS 特性，是加密根卷可引导的必要条件。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 lua loader 可探测已安装内核清单——引导链具备多内核识别能力，升级失败后的恢复路径因此更清楚。", evs[3]),
]
dates = {"SRC-ref:11514": "2020-10-30", "SRC-ref:11513": "2019-11-04", "SRC-ref:11499": "2018-10-11"}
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
    "12.1.1 问 64 位如何成为主要运行环境。12.2 说明的两条分别从减法与加法两侧给出样本。",
    "引文 A：mps(4) 驱动已从 32 位 GENERIC 内核配置中移除。",
    "A 段是减法：32 位默认内核的驱动集缩小，存储控制器 mps 不再默认编译；32 位环境的功能面因此变窄。",
    "引文 B：ixl(4) 驱动现于 powerpc64 默认启用。",
    "B 段是加法：64 位平台（powerpc64）的默认驱动集扩大，网络控制器 ixl 不再需要手工加载。",
    "thesis 说“12.0 期 64 位系统成为主要运行环境，32 位退为兼容目标”——A 支持“32 位退”，B 支持“64 位进”，方向明确。",
    "但“主要运行环境”是一个数量判断，两条条目只证默认配置的取舍，不证装机量或官方 Tier 定位。",
    "这一点须辨析：默认驱动集的收缩与扩张，是维护者判断“谁在用”的间接证据；判断本身可核，数量结论不可由本节得出。",
    "mps 的选择也有技术含义：它是 SAS 控制器驱动，服务器常见；把它移出 32 位 GENERIC，等于承认 32 位服务器场景已不构成维护理由。",
    "ixl 的默认启用则是相反信号：powerpc64 的服务器／高性能网络场景仍值得默认支持，哪怕是相对小众的架构。",
    "两条合看，取舍线不在“新旧”，而在“平台角色”：32 位被当作兼容目标，64 位被当作主力目标。",
    "这与 11.8 的平台档位表可以互证：档位是制度表述，默认驱动集是工程表述；两者方向一致时，判断较稳。",
    "对用户，影响的分布不均：仍用 32 位跑服务器的用户会失去默认 mps 支持，须自行编译或换平台；普通 32 位用户几乎无感。",
    "对维护者，减法比加法省事：少一个架构的默认配置，就少一份测试矩阵与构建时间；这也是资源约束下的理性选择。",
    "从史料看，“主要环境”的正式判据在项目文档（平台 Tier 与支持政策），发行说明只给工程痕迹；本节属痕迹层。",
    "因此本节的结论应写成“方向可核、数量待证”，不应写成“12.0 时 64 位已占多数”。",
    "与 12.1.2 的分工：12.1.2 问计量尺，本节问方向；计量须安装统计或发布件数据，本节无此材料。",
    "与 11.7.x 的呼应：发行件组合的重排与默认驱动集的变化同源，都是平台重心的工程表现。",
    "限度：两条都是单点样本，且都出自 12.2；12.0 与 12.1 的同类条目未在引文中，样本代表性有限。",
    "若要补强，可取 12.x 各版的平台公告与 Tier 表变动，做跨版对照；本节只完成方向定位。",
    "小结：32 位默认驱动集收缩（mps 移出）与 64 位默认驱动集扩张（ixl 于 powerpc64 启用）构成方向证据；数量结论须另证。",
    "还有一层要说明：默认配置的变动是可逆的，后续版本可能再调整；本节的判断以 12.2 时点为限。",
    "把时点标明，是避免把阶段性配置读成永久趋势；这也是本卷反复强调的“偶然性优先”的落法。",
    "12.1 的节题用了“逐渐”一词，这本身值得记：逐渐意味着过程，而非某版一蹴而就；本节样本落在 12.2，恰是过程的中点。",
    "“兼容目标”的制度含义也要说清：它不等于“不支持”，而是默认配置与测试投入不再以它为主；用户仍可自编内核保留功能。",
    "powerpc64 的位置另有意味：它并非主流架构，ixl 仍被默认启用，说明“服务器用途”而非“装机量”才是默认配置的判据之一。",
    "若换用其他计量尺，结论可能不同：按 ports 构建目标数、按发行介质组合、按官方 Tier 表，三种尺子量出的“主要”并不一致。",
    "本节选默认驱动集作尺子，理由是它可核、逐条、带提交号；代价是它只反映维护者预期，不反映实际装机分布。",
    "默认值还有一层可逆性：用户可覆盖，项目也可在下版改回；因此默认配置是“政策痕迹”，不是“事实 census”。",
    "把这一点讲明，读者才不会把一条 r 号读成一份统计报告；史料的性质决定了结论的强度。",
]

P2 = [
    "12.5.3 问链路完整性如何验收。12.1 与 12.0 说明的两条都落在引导链的能力上。",
    "引文 A：loader(8) 更新为可从启用 large_dnode 特性的 ZFS 数据集引导。",
    "A 段是文件系统侧的引导能力：large_dnode 是 ZFS 的新特性，引导器能读它，根卷才可能建在新特性上。",
    "引文 B：lua loader(8) 更新为可探测已安装内核清单以便引导。",
    "B 段是引导器的可用性：能列出已安装内核，用户就可在升级失败时选择旧内核启动。",
    "thesis 说“链路完整性以一次安装即可引导加密根卷验收”——两段支持“链路各环节可用”，但都不含“一次安装”与“加密根卷”的联合验证。",
    "这一点必须辨析：验收是一个动作，需要安装测试的记录；发行说明只记组件能力，不记测试结果。",
    "换言之，本节能证的是“必要条件具备”，不能证“验收通过”；后者须查 errata、安装报告或测试日志。",
    "为何仍把这两条放在本节？因为它们正是链路的两个易断点：文件系统特性读不了，根卷起不来；内核清单读不了，回退无门。",
    "与 12.5.1 的分工：12.5.1 记安装选项（UEFI+GELI），12.5.2 记加密与启动的耦合，本节记引导链的能力边界。",
    "三节合看，链路才算完整：安装端给选项、耦合端给约束、引导端给能力；缺任一端，验收都无从谈起。",
    "large_dnode 的意义还在于版本兼容：新特性默认不一定启用，但引导器必须先会读，否则用户一开特性就无法启动。",
    "这类“引导器先行”的顺序，是 FreeBSD 引导链维护的惯例；它把风险前置到引导器，而非留给用户。",
    "lua loader 的内核探测则是另一方向的稳健性：多内核并存是 FreeBSD 的传统，探测能力让传统在 lua 时代延续。",
    "从史料看，两条都属“能力条目”，可核性强（提交号、特性名明确），但都不含验收判据；这是本节证据的硬边界。",
    "验收判据若要成文，应包含：安装介质、分区方案、GELI 参数、引导模式（UEFI／BIOS）、失败回退步骤；这些本节都没有。",
    "因此本节的写法是“给判准、标缺口”：判准由编纂提出，缺口由史料如实标出。",
    "对读者，这样的写法比“链路完整，验收通过”更有用：它告诉你去哪里找验收证据，而不是替你下结论。",
    "与 11.3.x 的呼应：UEFI 的引入步骤与安全启动的签名环节，是链路的上游；本节是下游的引导验证。",
    "限度：两条引文分属 12.0 与 12.1，时间上早于 12.2 的安装器改进；链路在 12.x 后期的形态须并读 12.2／12.3。",
    "小结：引导链的两项能力（读 large_dnode 的 ZFS 根卷、探测多内核）有据；“一次安装即引导加密根卷”的验收记录本节无据，属编纂判准。",
    "还有一类间接证据可补：errata 中 loader 的缺陷修复记录（如内存碎片化问题），说明引导链在 12.x 期一直在被检验与修补。",
    "这类记录的价值在于“反向验收”：缺陷被发现并修复，等于链路曾被真实使用；但它仍不是一次性安装验收的正面记录。",
    "“一次安装”的含义也应拆开：介质引导、分区、加密设置、安装、重启，五个环节任一失败都算链路断；本节只覆盖其中两个能力点。",
    "加密根卷还有额外风险点：引导期口令输入、键盘布局与控制台可用性；这些在发行说明里通常不写，却直接决定验收成败。",
    "因此编纂判准若要完整，应把“可输入、可解密、可挂载、可启动”四步都列入；本节只完成“可挂载、可启动”的能力侧。",
    "把判准写出来并标明缺口，是本节的方法论选择：与其含糊地说“链路完整”，不如明确说“哪几步有据、哪几步无据”。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b070）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11514", b2, "CL-RM-%d" % cmin, "12.2 说明记：mps(4) 移出 32 位 GENERIC。", SRC2),
        block("11514", b2, "CL-RM-%d" % (cmin + 1), "12.2 说明记：ixl(4) 于 powerpc64 默认启用。", SRC2)]
blk2 = [block("11513", b1, "CL-RM-%d" % (cmin + 2), "12.1 说明记：loader 可从 large_dnode 的 ZFS 数据集引导。", SRC1),
        block("11499", b0, "CL-RM-%d" % (cmin + 3), "12.0 说明记：lua loader 可探测已安装内核清单。", SRC0)]

write2(BASE + r"\12.1-64 位系统逐渐成为 FreeBSD 的主要运行环境\12.1.1-64 位成为主要环境.md",
       "12.1.1", "12.1", "64 位成为主要环境",
       "12.0 期 64 位系统成为主要运行环境，32 位退为兼容目标。",
       "2026-12-10 g6-b070 以 12.2 注记（ref 11514，L3）填充；方向可核，数量结论待证",
       P1, q1, q2, blk1)
write2(BASE + r"\12.5-UEFI、磁盘加密与安装流程开始形成完整链路\12.5.3-链路完整性的验收.md",
       "12.5.3", "12.5", "链路完整性的验收",
       "链路完整性以一次安装即可引导加密根卷验收。",
       "2026-12-10 g6-b070 以 12.1／12.0 注记（ref 11513／11499，L3）填充；组件能力有据，验收记录无据",
       P2, q3, q4, blk2)

c.close()
r.close()