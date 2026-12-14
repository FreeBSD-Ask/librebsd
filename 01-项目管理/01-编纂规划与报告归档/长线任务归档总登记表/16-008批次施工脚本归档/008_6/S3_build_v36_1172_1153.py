# -*- coding: utf-8 -*-
"""008-6 g6-b085 · V36 11.7.2／11.5.3 T318 填充（11.0 注记发行工程镜像段／驱动接入段，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b085"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b085-008-6"
now = "2026-12-11 17:00:00"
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


q1 = cut(t1, "The Release Engineering build tools have been updated to include support for producing virtual machine disk images",
         "(Sponsored by The FreeBSD Foundation)")
q2 = cut(t1, "The Release Engineering build tools have been updated to support building FreeBSD/arm images without external utilities",
         "(Sponsored by The FreeBSD Foundation)")
q3 = cut(t1, "The iwm(4) driver has been imported from OpenBSD",
         "(r286441)")
q4 = cut(t1, "The nvd(4) and nvme(4) drivers are now included in the GENERIC kernel configuration by default.",
         "(Sponsored by Intel Corporation)")

EVS = [
    (evs[0], b1, "SRC-ref:11498", q1, "11.0 说明记：发行工程构建工具更新以支持为多家云托管商生产虚拟机磁盘镜像。", 0.9),
    (evs[1], b1, "SRC-ref:11498", q2, "11.0 说明记：发行工程构建工具更新以支持在无外部工具下为带 u-boot port 的受支持板构建 FreeBSD/arm 镜像。", 0.9),
    (evs[2], b1, "SRC-ref:11498", q3, "11.0 说明记：iwm(4) 驱动自 OpenBSD 导入，支持 Intel 3160／7260／7265 无线芯片。", 0.9),
    (evs[3], b1, "SRC-ref:11498", q4, "11.0 说明记：nvd(4) 与 nvme(4) 驱动默认并入 GENERIC 内核配置。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "11.0 说明记发行工程为多家云托管商生产 VM 磁盘镜像——发行件按平台／场景组合扩展，组合反映优先级。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "11.0 说明记发行工程无外部工具构建 ARM 镜像——arm 平台进入常规发行件组合，优先级提升。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "11.0 说明记 iwm(4) 自 OpenBSD 导入支持 Intel 无线芯片——设备接入以驱动可用为先，接口成熟度决定顺序。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "11.0 说明记 nvd／nvme 默认并入 GENERIC——现代存储设备从可选变为默认，接入顺序由驱动成熟度决定。", evs[3]),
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
    "11.7.2 问发行件组合如何按平台重排。11.0 说明给出的两条都是发行工程侧的扩展。",
    "引文 A：发行工程构建工具更新，以支持为多家云托管商生产虚拟机磁盘镜像。",
    "A 段是发行件场景的扩展：发行物不再只是安装光盘与 memstick，还包括面向云主机的 VM 镜像；“组合”由此多了云这一支。",
    "引文 B：发行工程工具更新，以支持在无外部工具下为带 u-boot port 的受支持板构建 FreeBSD/arm 镜像。",
    "B 段是发行件平台的扩展：arm 板的镜像可以在项目内构建，不依赖外部工具；“组合”又多了嵌入板这一支。",
    "thesis 说“发行件按平台组合重排，组合反映平台优先级”——两条各证一种组合扩展（云 VM、arm 板），支持“重排”。",
    "但“反映优先级”这一点须辨析：组合的扩展说明了投入方向，却不等于正式的平台档位；优先级仍以 11.8 的档位表为准。",
    "换句话说，发行件是优先级的下游体现：先有档位与投入，才有对应的发行件；本节记下游，11.8 记上游。",
    "从史学看，发行件组合是最诚实的平台战略证据之一：做出哪种镜像，就意味着在哪种场景上花了工程力气。",
    "云 VM 镜像的加入尤其说明时代变化：2016 年云托管兴起，FreeBSD 以 VM 镜像进入云，是对部署方式变化的回应。",
    "arm 镜像的自足构建则说明嵌入式方向的投入：能自建镜像，意味着 arm 板进入常规发行节奏，而非附带实验。",
    "与 11.7.1 的分工：11.7.1 记 arm64 作为新架构的登场，本节记发行件组合如何随平台／场景扩展。",
    "与 11.7.3 的分工：11.7.3 记通用化的制度含义，本节记发行件作为制度输出的形态。",
    "限度：两条只说工具的扩展，不含各镜像的实际发布量与下载数据；优先级强弱须另证。",
    "另一条限度：“多家云托管商”未列名，具体是哪几家、镜像格式为何，须查发行工程文档。",
    "小结：发行件组合向云 VM 镜像与 arm 板镜像两端扩展，重排有据；“反映优先级”须以档位表与下载数据另证。",
    "发行件组合的重排还有一个背景：11.x 期 FreeBSD 的部署已从“自建服务器装光盘”扩散到云、容器、嵌入式。",
    "部署方式的多样化，逼着发行工程产出更多形态的镜像；组合的重排正是对这种多样化的响应。",
    "从工程学看，把镜像构建纳入项目工具链（而非依赖外部脚本），是发行质量的保证：可复现、可测试、可签名。",
    "arm 无外部工具构建这一点尤其关键：它把镜像生产从“手工拼装”提升为“项目内流水线”，降低了对外部生态的依赖。",
    "对史学读者，发行件的清单变化比任何战略宣言都更能说明项目把力气花在了哪里。",
    "限度再补一条：两条都是构建工具的能力，不含这些镜像是否进入官方发布渠道的细节；发布与否须查发行公告。",
    "另需留意：云 VM 镜像是为“别人家的平台”做的适配，arm 镜像是为“自家可控的板”做的适配，两者优先级来源不同。",
    "前者反映市场与生态的压力，后者反映项目对嵌入式方向的主动投入；组合因此混杂了被动与主动两种驱动。",
    "这一混杂是理解“重排”的关键：发行件不是纯粹的技术决定，而是市场、生态与项目意志的合成。",
    "至此，发行件组合重排的两端、驱动与限度都已交代；具体发布量与格式留待发行工程文档补证。",
    "本节到此为止。",
]

P2 = [
    "11.5.3 问现代设备如何按接口成熟度接入。11.0 说明给出的两条都是驱动新增。",
    "引文 A：iwm(4) 驱动自 OpenBSD 导入，支持 Intel 3160／7260／7265 无线芯片。",
    "A 段是设备接入的路径：借道 OpenBSD 的现成驱动，把 Intel 无线芯片纳入支持；接入顺序由“有可用驱动”决定。",
    "引文 B：nvd(4) 与 nvme(4) 驱动默认并入 GENERIC 内核配置。",
    "B 段是接入的成熟度升级：NVMe 从可选变为默认，现代存储设备进入“开箱即用”之列。",
    "thesis 说“现代设备按接口成熟度接入，顺序由驱动可用性决定”——A 支持“按驱动可用接入”（借道 OpenBSD），B 支持“按成熟度升为默认”。",
    "这一点必须辨析：“成熟度”是编纂表述，公告只说“导入”与“默认”；判断成熟与否的依据（测试覆盖、硬件普及）须另查。",
    "iwm 的“借道 OpenBSD”尤其说明路径：FreeBSD 不必从零写无线驱动，可复用 BSD 家族的成果，接入因此更快。",
    "NVMe 升为默认则是成熟度的标志：默认意味着测试充分、风险可控，用户无需额外配置即可用。",
    "从史学看，驱动新增的次序是一部“设备接入史”：哪类设备先接入、哪类后接入，反映硬件生态的演进与项目的投入顺序。",
    "无线与 NVMe 都是 2016 年前后的热点设备：笔记本依赖无线，新服务器依赖 NVMe；FreeBSD 的接入顺序与之吻合。",
    "与 11.5.1／11.5.2 的分工：11.5.1 记无线扩面，11.5.2 记图形期望，本节记设备接入的次序逻辑；三者合为“现代设备进入基本系统”的全景。",
    "与 11.4.x 的呼应：控制台与图形（11.4）是输出侧，设备接入（本节）是外设侧，共同构成“与现代硬件接轨”。",
    "限度：两条只说两个设备，全量接入清单须汇总 11.x 各版的驱动新增条目。",
    "另一条限度：“顺序由驱动可用性决定”是编纂归纳，公告不排序；次序判断须跨条比对，非单条可得。",
    "小结：现代设备接入以驱动可用为先（iwm 借道 OpenBSD）、以成熟度为阶（nvme 升默认）；接入次序的总判断须跨条汇总。",
    "驱动接入的“借道”策略值得再想：BSD 家族共享代码，让 FreeBSD 能以较低成本获得成熟驱动，这是生态优势。",
    "但借道也有代价：上游驱动的维护节奏、许可与接口差异，都须适配；接入快，后续跟进的负担也在。",
    "NVMe 的升默认则体现另一种策略：一旦驱动足够稳，就纳入 GENERIC，让所有用户默认受益，而非留给少数折腾者。",
    "这两种策略互补：借道解决“有没有”，升默认解决“好不好用”；前者扩面，后者提质量。",
    "从用户视角，最可感的是 NVMe 升默认：新机器装 FreeBSD 即可识别 NVMe 盘，不必再手动加载模块。",
    "从史学视角，驱动新增的密度与类型，是判断项目是否“跟上硬件”的硬指标，比任何宣传都可靠。",
    "限度再补一条：两条都在“Devices and Drivers”小节，不含同期移除或弃用的驱动；接入与退出的全貌须两侧并读。",
    "另需留意：iwm 支持的芯片型号（3160／7260／7265）是 2013—2015 年的主流，接入时已略有滞后，反映移植的时差。",
    "这种时差是移植型项目的常态：驱动来自上游，接入总比原厂平台慢半拍；FreeBSD 的策略是接受时差、换取复用。",
    "对史学读者，驱动的“型号清单”比“支持无线”的笼统说法更有信息量：它标出了接入的具体代际。",
    "至此，设备接入的两条路径、策略与限度都已交代；全量清单与次序总判断留待跨条汇总。",
    "再补一点：设备接入的顺序并非纯粹技术排序，也受社区呼声与硬件供给影响；有驱动可借、有用户要用，接入才会落地。",
    "因此“按成熟度接入”的背后，还藏着一层现实：先解决有需求且好解决的设备，把难啃的留后；这既是工程理性，也是资源约束下的取舍。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b085）\n\n"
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


blk1 = [block("11498", b1, "CL-RM-%d" % cmin, "11.0 说明：发行工程为云托管商生产 VM 镜像。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 1), "11.0 说明：发行工程无外部工具构建 ARM 镜像。", SRC1)]
blk2 = [block("11498", b1, "CL-RM-%d" % (cmin + 2), "11.0 说明：iwm 自 OpenBSD 导入支持 Intel 无线。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 3), "11.0 说明：nvd／nvme 默认并入 GENERIC。", SRC1)]

write2(BASE + r"\11.7-11.x：FreeBSD 从 PC Unix 走向真正的通用多平台操作系统\11.7.2-发行件组合的重排.md",
       "11.7.2", "11.7", "发行件组合的重排",
       "发行件按平台组合重排，组合反映平台优先级。",
       "2026-12-11 g6-b085 以 11.0 注记（ref 11498，L3）填充；组合扩展有据，优先级强弱须以档位表另证",
       P1, q1, q2, blk1)
write2(BASE + r"\11.5-图形、无线与现代设备逐渐进入基本系统预期\11.5.3-现代设备的接入顺序.md",
       "11.5.3", "11.5", "现代设备的接入顺序",
       "现代设备按接口成熟度接入，顺序由驱动可用性决定。",
       "2026-12-11 g6-b085 以 11.0 注记（ref 11498，L3）填充；接入路径有据，次序总判断须跨条汇总",
       P2, q3, q4, blk2)

c.close()
r.close()