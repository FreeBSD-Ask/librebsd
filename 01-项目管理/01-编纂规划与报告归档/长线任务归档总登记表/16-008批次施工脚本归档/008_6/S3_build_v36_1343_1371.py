# -*- coding: utf-8 -*-
"""008-6 g6-b073 · V36 13.4.3／13.7.1 T318 填充（13.0 注记 ARMv5／i686／arm64／powerpc64le 段，ref 3912）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b073"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b073-008-6"
now = "2026-12-10 15:00:00"
SRC3 = "FreeBSD PROJECT. FreeBSD 13.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b3, t3 = r.execute("select id, block_content from fulltext_blocks where reference_id='3912'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t3, "Removed support for version 5 of the 32-bit ARM architecture.",
         "now defaults to a TARGET_ARCH of armv7 .")
q2 = cut(t3, "Several bugs in compiler support for i486 code generation",
         "to offset the minor pain for those few users of the older technology.")
q3 = cut(t3, "The 64-bit ARM architecture known as arm64 or AArch64 is promoted to Tier-1 status for FreeBSD 13.",
         "Tier-1 status for FreeBSD 13. Announcement")
q4 = cut(t3, "powerpc64le (64-bit little endian port) was introduced",
         "targeting POWER8 and newer processors.")

EVS = [
    (evs[0], b3, "SRC-ref:3912", q1, "13.0 说明记（arm）：移除对 ARMv5（32 位 ARM 第 5 版）的支持，TARGET=arm 现默认 TARGET_ARCH=armv7。", 0.9),
    (evs[1], b3, "SRC-ref:3912", q2, "13.0 说明记（i386 用户态）：i486 代码生成的编译器支持存在多个缺陷，说明其在生态中用量少；i686 长期为生态默认、测试与优化更多，故改为 i686 默认。", 0.9),
    (evs[2], b3, "SRC-ref:3912", q3, "13.0 说明记（arm64）：arm64／AArch64 在 FreeBSD 13 被提升为 Tier-1 状态。", 0.9),
    (evs[3], b3, "SRC-ref:3912", q4, "13.0 说明记（POWER）：引入 powerpc64le（64 位小端移植），面向 POWER8 及更新处理器。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "13.0 说明记移除 ARMv5、TARGET=arm 默认 armv7——32 位 ARM 的旧版本退出，构建目标向 armv7 集中，测试矩阵因此收缩。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "13.0 说明记改以 i686 为 32 位默认，理由含 i486 编译器缺陷、生态测试集中在 i686 与 64 位上的 lib32——工程资源随测试重心转向主流平台。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "13.0 说明记 arm64 提升为 Tier-1——档位表的上端被改写，边界以档位形式固定。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "13.0 说明记引入 powerpc64le 并面向 POWER8 及更新——平台清单增列，小端 64 位 POWER 进入支持范围。", evs[3]),
]
dates = {"SRC-ref:3912": "2021-04-13"}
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
    "13.4.3 问 32 位世界与主体系统分离的工程后果。13.0 说明给了两处配置层面的变动。",
    "引文 A：移除对 ARMv5 的支持，TARGET=arm 现默认 TARGET_ARCH=armv7。",
    "A 段是构建目标的收缩：arm 不再指 ARMv5，构建矩阵少了一个架构代次。",
    "引文 B：i486 代码生成的编译器支持存在多个缺陷，说明其用量少；i686 长期为生态默认、测试与优化更多，故改为 i686 默认。",
    "B 段给出的是判据，不是结论：编译器缺陷反映用量，生态测试集中在 i686，所以默认跟着测试走。",
    "thesis 说“分离减少测试矩阵，工程资源转向一级平台”——A 支持“矩阵减少”，B 支持“资源随测试重心转移”。",
    "但“测试矩阵”这个词在引文中没有出现；本节只有构建默认与编译器证据，矩阵规模须另证。",
    "这一点要辨析：默认架构改变的直接后果是构建产物变化，测试矩阵是否同步收缩，要看 CI 配置与发布件清单。",
    "B 段的最后一层理由很有分量：多数 32 位测试是在 64 位硬件上用 lib32 做的；这意味着 32 位的“测试主场”其实在一级平台之内。",
    "由此，分离不是抛弃 32 位用户，而是把 32 位的验证并入 64 位平台的流程；资源转向是结构性的，不是政策性的。",
    "ARMv5 的移除则是另一条线：它连“并入”都没有，直接退出支持；旧代次硬件没有 lib32 式的替代路径。",
    "两条并读，分离的两种形态出现了：可并入者（i386→lib32）与不可并入者（ARMv5），前者留兼容，后者断代。",
    "对用户，影响取决于所处形态：i386 用户仍可在 64 位硬件上跑 32 位程序，ARMv5 用户则须换硬件。",
    "对项目，减矩阵的收益是可计的：构建时间、镜像体积、测试人力都随架构数线性下降。",
    "从史学看，这类配置变动比宣言更能说明“资源转向”：默认值是最诚实的资源分配表。",
    "与 13.4.x 的分工：13.4.1／13.4.2 记分离的制度面，本节记工程面；两节合看才是完整分离。",
    "与 13.7.1 的呼应：矩阵收缩的同时，档位表在上端改写（arm64 升 Tier-1）；一减一增，边界因此清晰。",
    "限度：两段都是 13.0 的单点配置，矩阵规模与资源投入的数字本节没有；须查 CI 与发布工程记录。",
    "小结：分离的工程后果包括构建目标收缩（ARMv5 退出、arm→armv7）与默认值随测试重心转移（i486→i686）；矩阵数字须另证。",
    "lib32 机制值得展开：64 位内核带 COMPAT_FREEBSD32，32 位库以 lib32 形式提供，测试在 64 位机上即可完成，成本远低于真机。",
    "ARMv5 则没有这条路：它是独立的 32 位指令集代次，无法借 64 位硬件验证，退出即断代。",
    "对仍用早期 ARM 板的用户，后果是具体的：无法再从源码构建当前分支，只能换 armv7 硬件或自行维护旧树。",
    "文本说 i486 用户是“少数”（few users），这是项目自述的用量判断，可作为“用户规模”判据的史料。",
    "默认值改变也不等于支持删除：i486 仍可显式指定 CPUTYPE 构建；默认只是资源分配的倾斜。",
    "矩阵的成本是乘法关系：架构数×分支数×提交数；少一个架构，三向成本同时下降。",
    "文本还提到这与多数 Linux 发行版的做法一致；说明默认上移是同期操作系统界的共同选择，而非 FreeBSD 独有。",
    "据此，“分离”在编纂上的含义应界定为：从主力矩阵移到兼容层，而不是把 32 位删掉。",
    "时间线上，13.0（2021-04）是分水岭；12.x 期 i386 仍属主力（见 12.1.1），两章并读可见转折。",
    "还要补一句：本节两条的证据都来自发行说明的架构章节，属“项目自述”；外力（硬件停产、上游工具链弃用）不在其中。",
    "也正因如此，本节不写“被迫”二字：资源转向是选择，选择的另一半（外部压力）须另找史料。",
]

P2 = [
    "13.7.1 问现代平台边界如何确定。13.0 说明的架构章节给了上端与新增两处变动。",
    "引文 A：arm64／AArch64 在 FreeBSD 13 被提升为 Tier-1 状态。",
    "A 段是档位上移：arm64 从新加入的平台变成核心平台，支持承诺随之升级。",
    "引文 B：引入 powerpc64le（64 位小端移植），面向 POWER8 及更新处理器。",
    "B 段是清单增列：平台集合多了一项，且限定了处理器代次（POWER8+）。",
    "thesis 说“13.x 期现代平台边界基本确定，边界以档位表与清单固定”——A 支持档位面，B 支持清单面。",
    "但“基本确定”是一个总体判断，两条变动只证边界在移动，不证移动已经停止。",
    "这一点须辨析：13.0 既有升档也有新增，边界在 13.x 起点仍在变化；说“确定”应指到 13.x 末期，而非 13.0 当时。",
    "档位表的意义在于承诺：Tier-1 意味着安全公告、发行件与工具链的完整支持；升档是资源承诺的加码。",
    "powerpc64le 的限定（POWER8+）则是清单的精细写法：平台不是一个名字，而是名字加最低代次。",
    "两条合看，边界的固定方式是双轨：档位定支持强度，清单定硬件范围；两者共同构成“边界”。",
    "对用户，档位与清单是可查的承诺表；对移植者，它们是准入线，决定新平台能否进入发行体系。",
    "从史学看，13.x 被称为“轮廓定型”期，本节的两条正是定型动作的样本：一升一增，边界由此可述。",
    "与 13.3.x 的分工：RISC-V 的进入是新增平台的另一例，13.3 记其过程，本节记档位与清单的写法。",
    "与 13.8.x 的关系：判据链解释“为何这样划”，本节只记“划成了什么样”。",
    "限度：两条都是单版记录，档位表的完整形态须查项目平台文档；本节不复制整表。",
    "另一条限度：13.x 后期的调整（如某些平台降档）不在本节引文中，边界末态须并读 13.1—13.2。",
    "小结：边界以档位（arm64 升 Tier-1）与清单（新增 powerpc64le，限 POWER8+）两轨固定；13.0 时点仍在移动，末态须并读全章。",
    "Tier-1 的承诺内容应说清：安全公告、发行构建、工具链与 ports 的完整支持；升档意味着这些都要跟上。",
    "arm64 的升档时点在 13.0 宣布，但服务器 arm64 生态的成熟更早；宣布是追认，不是起点。",
    "powerpc64le 的低端限定（POWER8+）也说明移植策略：以新代次为目标，不为全代硬件做兼容。",
    "“边界”因此有两层：支持（谁能跑）与承诺（谁被保证）；档位管后者，清单管前者，两层不可混。",
    "与 x86 对照：amd64 长期独占 Tier-1，arm64 升档使 Tier-1 不再单一；这是 13.x 的结构变化。",
    "正式档位表在项目网站，发行说明只是宣布；本节引文属“宣布”层，表格本体须另引。",
    "边界稳定性的度量可以取档位变动频率：13.x 就本节所见只升不降，14.x 起出现 32 位退役（见 14.1）。",
    "所以“基本确定”宜读作阶段性稳定：13.x 末期已埋下 14.x 退役的伏笔，边界不是终点。",
    "清单增列也有门槛：新平台须过工具链、驱动、包构建三面验证（与 13.3.3 呼应），不是宣布即可。",
    "从史学看，档位表是“承诺的清单”，比硬件支持列表更能反映资源分配；本节选它作边界证据，理由在此。",
    "RISC-V 的位置可作反例：13.x 期它进入发行体系但未升档，说明“进入”与“升档”是两步，不可并作一步。",
    "把这套两轨制记住，再看 14.x 的 32 位退役（14.1）：那是清单的减法，档位表本身未动，处置方式不同。",
    "最后：边界的“确定”终归是编纂判断，史料只给动作；本节把动作列清，判断留给读者复核。",
    "若读者需要更硬的边界证据，可取项目平台文档的档位表逐年对照，那是另一层材料，本节未引。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b073）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 13\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3912", b3, "CL-RM-%d" % cmin, "13.0 说明：ARMv5 移除、arm 默认 armv7。", SRC3),
        block("3912", b3, "CL-RM-%d" % (cmin + 1), "13.0 说明：i486→i686 默认及理由。", SRC3)]
blk2 = [block("3912", b3, "CL-RM-%d" % (cmin + 2), "13.0 说明：arm64 升 Tier-1。", SRC3),
        block("3912", b3, "CL-RM-%d" % (cmin + 3), "13.0 说明：引入 powerpc64le（POWER8+）。", SRC3)]

write2(BASE + r"\13.4-传统 32 位世界与主体系统开始明显分离\13.4.3-分离引起的工程后果.md",
       "13.4.3", "13.4", "分离引起的工程后果",
       "分离减少测试矩阵，工程资源转向一级平台。",
       "2026-12-10 g6-b073 以 13.0 注记（ref 3912，L3）填充；目标收缩与默认值有据，矩阵数字待证",
       P1, q1, q2, blk1)
write2(BASE + r"\13.7-13.x：FreeBSD 现代平台边界基本确定\13.7.1-现代平台边界的确定.md",
       "13.7.1", "13.7", "现代平台边界的确定",
       "13.x 期现代平台边界基本确定，边界以档位表与清单固定。",
       "2026-12-10 g6-b073 以 13.0 注记（ref 3912，L3）填充；档位与清单两轨有据，“基本确定”须看末期",
       P2, q3, q4, blk2)

c.close()
r.close()