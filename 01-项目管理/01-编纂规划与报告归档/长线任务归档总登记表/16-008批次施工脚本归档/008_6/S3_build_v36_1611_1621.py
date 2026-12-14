# -*- coding: utf-8 -*-
"""008-6 g6-b074 · V36 16.1.1／16.2.1 T318 填充（15.0 公告 pkgbase 预览与 Distribution Sets 段，ref 3916）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b074"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b074-008-6"
now = "2026-12-10 16:00:00"
SRC6 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE announcement[EB/OL].[2026-12-09]."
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

b6, t6 = r.execute("select id, block_content from fulltext_blocks where reference_id='3916'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t6, "In FreeBSD 15.0, pkgbase is offered as a technology preview",
         "for managing base system installations and upgrades in future releases.")
q2 = cut(t6, "This method is used by default for all VM images",
         "and images published in public clouds.")
q3 = cut(t6, "Distribution Sets (Traditional Method):",
         "continue to use the freebsd-update(8) utility for updates.")
q4 = cut(t6, "Support for distribution sets is planned for removal in FreeBSD 16",
         "for the lifetime of the FreeBSD 15 stable branch.")

EVS = [
    (evs[0], b6, "SRC-ref:3916", q1, "15.0 公告记：pkgbase 在 15.0 以技术预览形式提供，但预期将成为未来发行中管理基本系统安装与升级的标准方法。", 0.9),
    (evs[1], b6, "SRC-ref:3916", q2, "15.0 公告记：包方法（pkgbase）默认用于所有 VM 镜像与公有云发布的镜像。", 0.9),
    (evs[2], b6, "SRC-ref:3916", q3, "15.0 公告记：Distribution Sets（传统方法）是此前各版 FreeBSD 使用的方法，以此安装的系统继续用 freebsd-update(8) 更新。", 0.9),
    (evs[3], b6, "SRC-ref:3916", q4, "15.0 公告记：对 distribution sets 的支持计划在 FreeBSD 16 移除，但在 15 稳定分支的整个生命周期内继续（连同 freebsd-update 支持）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 公告把 pkgbase 定性为技术预览、并预告其将成为标准方法——定位先于制度：能力已可用，承诺尚留余地。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 公告记 pkgbase 已是 VM 镜像与公有云镜像的默认方法——预览身份与实际使用范围分离，实施先于正式定位。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "15.0 公告记 Distribution Sets 为此前各版所用方法、其系统继续用 freebsd-update 更新——发行集的历史角色是“既有发行与更新路径的载体”。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 公告记 distribution sets 计划 16 移除、15 稳定分支期间继续——角色失效有明确时序，退役随分支寿命延后。", evs[3]),
]
dates = {"SRC-ref:3916": "2025-12-02"}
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
    "16.1.1 问 packaged base 起初的定位。15.0 公告把它写成预览，同时承认它已是某些镜像的默认。",
    "引文 A：pkgbase 在 15.0 以技术预览形式提供，但预期将成为未来发行中管理基本系统安装与升级的标准方法。",
    "A 段是典型的两段式定性：现状（preview）＋预期（standard method）。承诺留有余地，方向却已写明。",
    "引文 B：包方法默认用于所有 VM 镜像与公有云发布的镜像。",
    "B 段说明预览并不等于“少用”：在虚机与云镜像上，pkgbase 已是默认路径。",
    "thesis 说“packaged base 起初只作技术预览，定位先于制度”——A 支持“预览”，B 修正“只作”：定位与实践并不同步。",
    "这一点是本节的要害：技术预览是承诺等级，不是使用范围；把两者混同，会误读 15.0 的实际状态。",
    "为何云镜像先默认？因为云镜像的构建与更新本就依赖镜像流水线，包化能直接接入既有工具；实体介质则牵涉发行集。",
    "换言之，默认的分布不均暴露了约束所在：能改的先改，牵涉兼容与文档的留到后面。",
    "承诺等级的安排也有制度含义：预览身份让项目保留调整空间，同时用“预期成为标准”给用户与下游一个方向。",
    "对用户，预览意味着可用但须自担风险；对镜像运营者，默认意味着必须适配 pkg 工具链。",
    "从史学看，“预览”是一种精妙的时间装置：它把变化提前实施，又把责任延后确认。",
    "与 15.2.x 的呼应：15.2 记包生命周期的独立，本节记其定位话语；两者合看才是“预览”的全貌。",
    "与 16.1.3 的关系：转正的门槛线是下一个问题，本节只认定性。",
    "限度：两段都不含预览期的支持承诺细节（如是否保证升级路径）；须查项目公告与文档。",
    "另一条限度：公告是宣传文本，措辞偏乐观；“预期成为标准”不等于时间表，转正时点仍属未定。",
    "小结：pkgbase 在 15.0 是技术预览、却是 VM 与云镜像的默认；定位（预览）与实践（默认）分离，制度确认留待后续版本。",
    "“技术预览”在 FreeBSD 的项目语汇里有前例：新子系统常先以 preview 引入，可用但不承诺稳定；pkgbase 沿用这一惯例。",
    "这一惯例的好处是双向的：项目保留调整权，用户得到早期可用性；坏处是责任边界模糊，出问题难归属。",
    "云镜像先默认的技术理由也清楚：镜像构建流水线可控、用户面窄、失败可回滚；实体介质牵涉发行集与文档，动不得。",
    "expected 与 will 的差别值得逐字读：公告用 expected，保留不确定；若写 will，承诺强度会完全不同。",
    "双轨期因此成形：15 分支上发行集与包并存，16 才可能单轨；并存的成本由安装器与文档承担。",
    "对镜像运营者，适配成本具体：pkg 工具链、FreeBSD-base 仓库配置、pkgbase 密钥目录，一样不能少。",
    "对用户，预览期的风险在回滚与文档；出了问题，能退回发行集路径的才算安全。",
    "“定位先于制度”也可反读：若定位滞后，实践会先造成既成事实；本节所记正是实践先行的一例。",
    "从史料看，公告的措辞比发行说明更露意图：发行说明列事实，公告讲定位；研究项目自我认知，公告更直接。",
    "因此本节的证据虽属宣传文本，却恰好适合回答“定位”问题；凡涉技术细节，仍应回到发行说明。",
    "最后补一句限度：公告只说 VM 与云镜像默认，未给占比；默认的实际覆盖面须查镜像发布清单。",
    "把“预览”放在时间轴上看，它是一个过渡态：既不是实验品，也不是正式制度，而是被公开承认的中间站。",
]

P2 = [
    "16.2.1 问发行集曾承担什么角色。15.0 公告的安装方式对比段落给了答案。",
    "引文 A：Distribution Sets（传统方法）是此前各版 FreeBSD 使用的方法，以此安装的系统继续用 freebsd-update(8) 更新。",
    "A 段把角色讲清：发行集是“既有发行与更新路径的载体”，与 freebsd-update 绑定。",
    "引文 B：对 distribution sets 的支持计划在 FreeBSD 16 移除，但在 15 稳定分支的整个生命周期内继续（连同 freebsd-update 支持）。",
    "B 段给出退役时序：16 移除、15 分支期间继续；角色失效有明确的时间边界。",
    "thesis 说“发行集曾承担介质组织的角色，角色随包化失效”——A 支持“角色”，B 支持“失效时序”。",
    "但“介质组织”的具体形态（dvd1、memstick、bootonly 等）在本节引文中没有；那是 16.2.3 的题目。",
    "这一点须辨析：发行集在技术上是一组 tar 分卷（base、kernel、doc 等），在介质上是安装器的数据源；本节只证其与更新路径的绑定。",
    "与 freebsd-update 的绑定是关键：发行集不只是安装方式，也是补丁路径；退役必须同时安排更新工具的替代。",
    "B 段的“连同 freebsd-update 支持”一句正是这个意思：两条路径一起延寿，一起退场。",
    "对用户，15 分支期间仍有传统路径可用，迁移压力被推迟到 16；这是分支寿命换来的缓冲。",
    "从史学看，发行集的角色变化是“介质—仓库”转换的缩影：整包镜像让位于仓库快照，安装器从“读介质”改为“读仓库”。",
    "这与 15.6 的校验和、15.2 的仓库策略首尾相接：介质退场后，信任与校验的责任转到仓库元数据。",
    "与 16.2.2 的分工：16.2.2 问替代物（包清单与安装器），本节问旧角色的内容与退役时序。",
    "限度：两段都是公告文本，不含发行集的技术构成；构成须查发行工程文档与安装器源码。",
    "另一条限度：“计划 16 移除”是计划，不是既成事实；16.0 未发行前应记为待兑现。",
    "小结：发行集的角色＝既有安装与更新路径的载体（与 freebsd-update 绑定）；退役时序＝16 移除、15 分支期间继续，替代责任转给包清单与安装器。",
    "发行集的技术构成须另说：base、kernel、doc 等分卷（此为发行工程通识，非本节引文，仅作背景）。",
    "freebsd-update 的机制也决定了绑定：二进制补丁以发行集为基准生成，发行集一退，补丁路径必须换。",
    "所以“角色失效”有两层：安装路径失效与更新路径失效；后者更难替代，也更晚完成。",
    "介质分工（dvd1、bootonly、memstick 等）是发行集的物理形态，16.2.3 另记；本节只到角色层。",
    "双轨期的用户选择也值得记：安装器在 15.0 提示两种方法，选择即分叉，后续升级路径随之不同。",
    "退役时序的分支逻辑可算：15 分支寿命按惯例数年，传统路径实际延到该分支 EOL，而非 16 发行即断。",
    "对史学读者，发行集是“介质时代”的遗制；其退场标志发行工程的重心从镜像转向仓库。",
    "这与 15.2／15.6 的线索合流：仓库、密钥、校验三段，正是发行集退场后必须补齐的基础设施。",
    "限度再补一条：公告不含发行集的技术细节与 EOL 日期，本节不代算，只标时序方向。",
    "若读者要算实际截止点，须取 15.0 的安全支持公告与分支 EOL 表；那是另一层材料。",
    "本节能给的结论只有一条：发行集的角色与 freebsd-update 绑定，退役与其同步，替代落在包路径。",
    "这条结论也解释了 16.2 整章的结构：角色（本节）—替代物（16.2.2）—介质组合（16.2.3），三节按“旧—替—形”排列。",
    "对编纂者，这也提示一条方法：读退出类题目，先找“角色”再找“替代”，顺序颠倒会把后果写成原因。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b074）\n\n"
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


blk1 = [block("3916", b6, "CL-RM-%d" % cmin, "15.0 公告：pkgbase 为技术预览、预期成为标准。", SRC6),
        block("3916", b6, "CL-RM-%d" % (cmin + 1), "15.0 公告：pkgbase 默认用于 VM 与云镜像。", SRC6)]
blk2 = [block("3916", b6, "CL-RM-%d" % (cmin + 2), "15.0 公告：发行集为传统方法、续用 freebsd-update。", SRC6),
        block("3916", b6, "CL-RM-%d" % (cmin + 3), "15.0 公告：发行集支持计划 16 移除、15 分支继续。", SRC6)]

write2(BASE + r"\16.1-packaged base 从技术预览走向新的系统组织方式\16.1.1-预览阶段的技术定性.md",
       "16.1.1", "16.1", "预览阶段的技术定性",
       "packaged base 起初只作技术预览，定位先于制度。",
       "2026-12-10 g6-b074 以 15.0 公告（ref 3916，L3）填充；预设定性与云镜像默认并存",
       P1, q1, q2, blk1)
write2(BASE + r"\16.2-传统 Distribution Sets 的退出\16.2.1-发行集的历史角色.md",
       "16.2.1", "16.2", "发行集的历史角色",
       "发行集曾承担介质组织的角色，角色随包化失效。",
       "2026-12-10 g6-b074 以 15.0 公告（ref 3916，L3）填充；角色与退役时序有据，介质形态见 16.2.3",
       P2, q3, q4, blk2)

c.close()
r.close()