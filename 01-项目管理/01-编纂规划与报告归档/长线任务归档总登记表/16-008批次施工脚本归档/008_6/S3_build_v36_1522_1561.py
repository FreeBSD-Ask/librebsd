# -*- coding: utf-8 -*-
"""008-6 g6-b071 · V36 15.2.2／15.6.1 T318 填充（15.0 注记 pkgbase 仓库配置与校验和段，ref 3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b071"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b071-008-6"
now = "2026-12-10 13:00:00"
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


q1 = cut(t7, "The recommended, and most secure approach",
         "# cp -R /usr/src/share/keys/pkgbase-15 /usr/share/keys/pkgbase-15")
q2 = cut(t7, "The FreeBSD-base package repository will need to be enabled before upgrading via pkg(8)",
         "-15.0.pkg")
q3 = cut(t7, "Users who do not have up to date sources installed",
         "the checksums will match on all platforms.")
q4 = cut(t7, "# sha256 -r /etc/pkg/FreeBSD.conf",
         "usr/share/keys/pkgbase-15/trusted/backup-signing-15")

EVS = [
    (evs[0], b7, "SRC-ref:3917", q1, "15.0 说明记（升级自旧发行）：最稳妥方式是使用 2025-11-27 22:00 UTC 之后 head／stable/15／releng/15.0 任一分支的源码树检出，复制 FreeBSD.conf.quarterly-release 为 /etc/pkg/FreeBSD.conf，并复制 pkgbase-15 密钥目录。", 0.9),
    (evs[1], b7, "SRC-ref:3917", q2, "15.0 说明记：升级前须先启用 FreeBSD-base 包仓库，并给出强制安装 FreeBSD-pkg-bootstrap-15.0.pkg 的命令与仓库 URL。", 0.9),
    (evs[2], b7, "SRC-ref:3917", q3, "15.0 说明记：源码不新鲜的用户可用较不安全但更简单的办法，在安装后校验校验和；因这些文件与架构无关，校验和在各平台一致。", 0.9),
    (evs[3], b7, "SRC-ref:3917", q4, "15.0 说明记：给出校验命令 sha256 -r 校验 /etc/pkg/FreeBSD.conf 与相关信任密钥文件。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 说明以 FreeBSD.conf.quarterly-release 为配置文件名并列 pkgbase-15 密钥目录——季度仓库与基本系统签名信任链在安装步骤中同时出现，仓库策略成为解耦的操作面。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 说明升级前须启用 FreeBSD-base 仓库并强制安装 bootstrap 包——基本系统包的获取入口与仓库名在发行说明中固定，解耦以仓库配置落地。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "15.0 说明记校验和在安装后可核、且与架构无关、各平台一致——制品可比对的前提被官方文本明确写出，可核性有据。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 说明给出 sha256 -r 校验命令与信任密钥文件路径——校验不仅是要求，且有可执行的核对程序。", evs[3]),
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
    "15.2.2 问生命周期与发行如何解耦。15.0 说明的升级步骤把仓库策略写成了可操作的命令。",
    "引文 A：最稳妥方式是使用 2025-11-27 22:00 UTC 之后任一分支的源码树检出，复制 FreeBSD.conf.quarterly-release 为 /etc/pkg/FreeBSD.conf，并复制 pkgbase-15 密钥目录。",
    "A 段有两件东西：一个以 quarterly 命名的配置文件，一套独立的 pkgbase-15 签名密钥。二者同时出现，说明仓库与信任链都是分开的。",
    "引文 B：升级前须先启用 FreeBSD-base 包仓库，并给出强制安装 FreeBSD-pkg-bootstrap-15.0.pkg 的命令与仓库 URL。",
    "B 段把仓库名、URL 与自举包名固定下来：基本系统的包不是从发行介质取，而是从名为 FreeBSD-base 的仓库取。",
    "thesis 说“季度与最新两套仓库并存，解耦以仓库策略实现”——A 直接支持 quarterly 一套的存在，B 支持仓库作为解耦操作面。",
    "但“latest”一套在本节引文中没有出现；quarterly-release 的文件名只证明季度一侧，两套并存须另证。",
    "这一点必须辨析：文件名是一条证据，政策是另一条；把 quarterly 的存在读成“两套并存”，是把单侧证据当双侧结论。",
    "密钥目录的独立性更硬：/usr/share/keys/pkgbase-15 是基本系统包专用信任目录，与 ports 的 pkg 密钥分开，签名与镜像可各自轮换。",
    "所以解耦的技术实质是三层：仓库名独立、配置文件独立、信任密钥独立；三者齐备，发布节奏才可能与发行版分开。",
    "对用户，代价是升级步骤变长：要选分支、复制配置、复制密钥、装 bootstrap；每一步都可能出错，这也是 15.0 被记为过渡态的原因。",
    "对镜像站，多一套仓库意味着多一份同步与校验负担；解耦的收益由项目与用户分享，成本落在基础设施与文档上。",
    "从史学看，这一段是“政策如何变成命令”的样本：抽象的解耦被写成 cp 与 pkg add，研究者可逐条复核。",
    "与 15.2.1 的分工：15.2.1 记包生命周期的独立性，本节记仓库策略如何实现解耦；两节合看才是完整链条。",
    "与 15.2.3 的关系：独立生命周期的风险由元数据校验吸收，本节只记仓库侧的安排，风险另节。",
    "限度：引文只有季度侧文件名，缺“latest”侧证据；两套并存的判据应查 pkg 仓库文档与镜像清单。",
    "另一条限度是时间：2025-11-27 22:00 UTC 这个截止点是升级指引的操作细节，不是政策生效日；两者不应混读。",
    "小结：解耦以仓库策略实现，证据是 FreeBSD.conf.quarterly-release 与独立 pkgbase-15 密钥目录、FreeBSD-base 仓库与 bootstrap 包；“两套并存”仅季度侧有据。",
    "quarterly 这个命名本身也是证据：季度分支按三个月滚动，文件名把节奏写进了配置，用户一看文件名就知道自己选的是哪条轨。",
    "密钥目录里能看到 awskms-15 与 backup-signing-15 两个名字，说明签名有主备两套信任；解耦要成立，信任链的冗余是前提。",
    "2025-11-27 22:00 UTC 这个截止点也值得记：源码树必须晚于该时刻，否则配置与密钥不对版；时间片由此成了操作门槛。",
    "bootstrap 包是自举问题的答案：新装系统还没有 pkg，必须先取一个包才能用包管理；这条路径的复杂度也是解耦的隐含成本。",
    "“较不安全但更简单”的措辞很少见：项目把两条路径的安全等级明说，让用户自选；这种分级本身是工程成熟的表现。",
    "与 Linux 发行版的 stable／testing 双轨相比，FreeBSD 的季度／最新两轨机制相似，但落在包仓库与密钥目录上，而非整棵树的快照。",
    "比较须另有外部源支撑，本节只用它作参照，不作论据；引用他项目时也应标明来源与版本。",
    "最后要提醒的是：仓库策略的成败不能只看 15.0，还要看 15.1 之后的镜像覆盖与用户迁移数据；本节只是起点记录。",
]

P2 = [
    "15.6.1 问可复现构建的硬指标。15.0 说明在升级一节意外地给出了最直接的证据。",
    "引文 A：源码不新鲜的用户可用较不安全但更简单的办法，在安装后校验校验和；因这些文件与架构无关，校验和在各平台一致。",
    "A 段是本节的核心：校验和被官方文本明确为“与架构无关、各平台一致”，这正是制品可比对的前提。",
    "引文 B：给出校验命令 sha256 -r 校验 /etc/pkg/FreeBSD.conf 与相关信任密钥文件。",
    "B 段把校验从要求变成程序：有命令、有文件清单，用户可照做；可核性因此不是口号。",
    "thesis 说“校验文件的生成是制品可比对的前提，可复现指标由此可核”——A 支持“可比对”，B 支持“可核”。",
    "但必须区分两件事：校验和一致（同一制品的不同副本可比对）不等于可复现构建（同源重建得到同一制品）。",
    "这一点是本节最重要的辨析：15.0 说明给的是前者，后者（reproducible builds）在全文中没有出现；两者不可混为一谈。",
    "可复现构建要求时间戳、路径、工具链版本都可控；校验和只要求分发过程不损坏、不被替换。",
    "所以本节的证据边界很明确：制品属性的“可核”有据，“可重建”无据；thesis 的后半句需要更强证据。",
    "为何仍把它放在 15.6.1？因为可比对是可复现的第一步：没有稳定的校验和，讨论重建一致就没有基准。",
    "这与 10.x 的可复现构建传统可以接上：WITH_REPRODUCIBLE_BUILD 之类的构建选项属另一条线，本节不涉及。",
    "对发行工程，架构无关文件的校验和一致还有实用价值：镜像站与 CDN 可用同一份校验清单，减少按架构维护的成本。",
    "对研究者，这类句子是难得的“元数据自述”：项目自己说明哪些文件与架构无关，等于披露了制品分类的逻辑。",
    "与 15.6.2 的分工：15.6.2 记验收条目（时间戳、路径、工具链），本节记校验和这一硬指标；两节合看才是完整验收面。",
    "与 15.2.2 的呼应：本节引文与 15.2.2 同出一节，说明包化与校验在 15.0 的升级指引里是同一套操作。",
    "限度：引文只覆盖配置文件与密钥文件，不含二进制包本身的校验；包体制品的可核性须查 pkg 仓库元数据。",
    "另一条限度：可复现构建的指标（如 diffoscope 结果、SOURCE_DATE_EPOCH）在发行说明中完全没有；本节只能标缺口。",
    "小结：架构无关文件校验和一致、并有 sha256 -r 命令可核，属“可比对”的硬指标；“可重建”属另一层，本节无据。",
    "校验的粒度也要说清：这里是文件级（配置与密钥），不是包级；粒度不同，可核的范围就不同。",
    "“架构无关”有技术前提：这些是文本配置与公钥，不含机器码；二进制包仍按架构分发，不能套用同一句。",
    "从引文可见输出形如“哈希 路径”两列，便于脚本比对；这类格式细节是自动化校验的基础。",
    "可复现构建的常见判据是三项：可固定的时间戳（如 SOURCE_DATE_EPOCH）、可固定的路径、可锁定的工具链版本；此为编纂归纳，须查项目文档。",
    "把这套判据与本节证据并置，就能看出差距：15.0 说明只给校验和一致，三项判据一项也未涉及。",
    "本节与 15.6.3 的分工也在此：15.6.3 问工具链可锁的工程底座，本节只问“可比对”这一层。",
    "发行说明通常不写构建属性，15.0 却写了校验段；这说明制品比对已被当作面向用户的需求，而非内部细节。",
    "这也给研究者一个提示：要找构建制度的证据，未必去构建文档，升级与分发章节往往更直接。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b071）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3917", b7, "CL-RM-%d" % cmin, "15.0 说明：quarterly-release 配置与 pkgbase-15 密钥目录。", SRC7),
        block("3917", b7, "CL-RM-%d" % (cmin + 1), "15.0 说明：升级前启用 FreeBSD-base 仓库并装 bootstrap 包。", SRC7)]
blk2 = [block("3917", b7, "CL-RM-%d" % (cmin + 2), "15.0 说明：架构无关文件校验和各平台一致。", SRC7),
        block("3917", b7, "CL-RM-%d" % (cmin + 3), "15.0 说明：sha256 -r 校验配置与信任密钥。", SRC7)]

write2(BASE + r"\15.2-基本系统首次拥有独立的软件包生命周期\15.2.2-生命周期与发行解耦.md",
       "15.2.2", "15.2", "生命周期与发行解耦",
       "季度与最新两套仓库并存，解耦以仓库策略实现。",
       "2026-12-10 g6-b071 以 15.0 注记（ref 3917，L3）填充；季度侧有据，latest 侧无据",
       P1, q1, q2, blk1)
write2(BASE + r"\15.6-构建与发行制品开始以可复现性为系统属性\15.6.1-可复现构建的硬指标.md",
       "15.6.1", "15.6", "可复现构建的硬指标",
       "校验文件的生成是制品可比对的前提，可复现指标由此可核。",
       "2026-12-10 g6-b071 以 15.0 注记（ref 3917，L3）填充；可比对有据，可重建无据",
       P2, q3, q4, blk2)

c.close()
r.close()