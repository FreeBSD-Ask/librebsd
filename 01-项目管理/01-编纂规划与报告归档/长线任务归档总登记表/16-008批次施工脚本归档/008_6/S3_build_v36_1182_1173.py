# -*- coding: utf-8 -*-
"""008-6 g6-b086 · V36 11.8.2／11.7.3 T318 填充（Platforms 页留痕/制度载体，ref 3920）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b086"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b086-008-6"
now = "2026-12-11 18:00:00"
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
         "32-bit x86 i386 Tier 2 Unsupported Unsupported")
q2 = cut(t1, "These platforms were supported by older versions of FreeBSD.",
         "64-bit RISC-V soft-float riscv64sf 13.5")
q3 = cut(t1, "Supported Platforms Here is a list of platforms supported by FreeBSD.",
         "by FreeBSD.")
q4 = cut(t1, "Last modified on : May 8, 2026 by Li-Wen Hsu", "Li-Wen Hsu")

EVS = [
    (evs[0], bid, "SRC-ref:3920", q1, "Platforms 页档位表以 14.x／15.x／16.x 三列记录各平台档位（amd64 全 Tier 1、i386 由 14.x Tier 2 降 15.x 起 Unsupported）。", 0.9),
    (evs[1], bid, "SRC-ref:3920", q2, "Platforms 页 Unsupported 表逐平台记 Last Supported Release（Alpha 6.4、arm 12.4、pc98 11.4、sparc64 12.4 等）。", 0.9),
    (evs[2], bid, "SRC-ref:3920", q3, "Platforms 页开宗以“Here is a list of platforms supported by FreeBSD”界定该页为受支持平台清单。", 0.9),
    (evs[3], bid, "SRC-ref:3920", q4, "Platforms 页页脚记“Last modified on May 8, 2026 by Li-Wen Hsu”，即该清单由具名维护者定期修订。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "Platforms 页三列档位表逐版次记平台档位（i386 由 Tier 2 降 Unsupported）——档位变更以版本列为载体留痕、可追溯。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "Platforms 页 Unsupported 表以“Last Supported Release”列逐平台记末版——退出时点明文可查，留痕可追溯。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "Platforms 页以“受支持平台清单”自界——平台清单作为正式文档存在，而非代码偶然的副产品。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "Platforms 页页脚署具名维护者与修订日——平台清单由专人定期维护，属制度性载体。", evs[3]),
]
dates = {"SRC-ref:3920": "2026-05-08"}
if not SKIP_DB:
    for idx, (ev, b2, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % b2, q, "en", fact, "quote",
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
    "11.8.2 问档位变更如何留痕、如何可追溯。Platforms 页的两张表就是留痕的实体。",
    "引文 A：档位表以 14.x／15.x／16.x 三列记各平台档位——amd64 各列 Tier 1，i386 由 14.x Tier 2 降为 15.x 起 Unsupported。",
    "A 段是“逐版次留痕”：每个平台的每一档都挂在具体版本列上，变更因此有坐标，可对照追溯。",
    "引文 B：Unsupported 表逐平台记 Last Supported Release——Alpha 6.4、arm 12.4、pc98 11.4、sparc64 12.4 等。",
    "B 段是“退出留痕”：每个退出的平台都记下最后一版，退出的时点因此明文可查。",
    "thesis 说“档位变更以发行说明记录，记录方式保证可追溯”——两条都把变更锚在版本号上，追溯性成立。",
    "但“以发行说明记录”这一点须辨析：留痕的载体是 Platforms 页的表格，而非逐版发行说明正文；两者是互补的两种记录。",
    "发行说明记“本版新增／移除了什么”，Platforms 页记“各平台在本版属第几档”——前者是事件，后者是状态表。",
    "从史学看，状态表比事件叙述更便于横向对照：想知道某平台在 14.x 与 15.x 的地位，看两列即可，不必翻两份说明。",
    "三列表还有一重价值：Projected 列把未来档位也写进去，等于提前留痕，用户可据此预判。",
    "与 11.8.1 的分工：11.8.1 记档位表如何呈现（矩阵），本节记表如何充当留痕载体（可追溯）。",
    "与 11.8.3 的分工：11.8.3 记更替排期的节奏，本节记排期被记录的方式（版本列＋末版列）。",
    "限度：两条都是 2026 年快照，14.x／15.x 列的历史含义须回各版注记，本节只记记录方式。",
    "另一条限度：Platforms 页不是唯一的留痕处，发行说明、提交日志亦记变更；本节只取这一载体。",
    "小结：档位变更以版本列（三列档位）与末版列（Unsupported）留痕，追溯性由版本号锚定；载体是状态表而非事件叙述。",
    "“可追溯”的实际价值在争议时显现：若有人质疑某平台何时被降级，三列表与末版列即为一手凭据。",
    "这也是开源治理的一个细节：把变更写成状态表，比写成长篇叙述更不易失真，也更便于自动化核对。",
    "对下游，读懂这张表就能预判支持窗口：某平台在 15.x 列是 Unsupported，就意味着 15.x 起不再获支持。",
    "从工程学看，状态表的维护成本低、信息密度高，是“留痕法”里性价比最高的一种。",
    "限度再补一条：状态表不记变更理由与决策过程，只记结果；要追溯“为何降级”，须另查邮件与提交。",
    "另需留意：末版列对某些平台（如 mips 系多个变体）并列多个末版，说明同族平台未必同步退出，留痕也因此更细。",
    "对史学读者，这种“按变体分别记账”的做法，比笼统的“某架构被移除”更能反映退出的实际颗粒度。",
    "至此，留痕的两种载体（版本列、末版列）与限度都已交代；变更理由与决策过程留待邮件与提交补证。",
    "再补一层：留痕法之所以重要，还因为它是“可复现调查”的入口——任何人想重建某平台的支持史，只需把逐版 Platforms 页／注记按时间排开。",
    "这种把历史压缩成可查表格的做法，与史学的“可核对性”追求相通：结论不必信叙述，可以自己查表验证。",
    "对归档者，留痕的价值还在于抗遗忘：多年后某平台何时退出无需回忆，末版列写得清清楚楚。",
    "这也解释为何项目愿意维护一张看似枯燥的表：它是记忆的外置，把易失的口头共识固化为可检索的记录。",
    "对照之下，事件叙述（发行说明正文）适合读故事，状态表适合查事实；留痕法把二者分工，各有其用。",
    "本节到此为止。",
]

P2 = [
    "11.7.3 问通用化的制度含义。Platforms 页本身就是“平台清单由制度维护”的证据。",
    "引文 A：页面开宗明义——“Here is a list of platforms supported by FreeBSD”，即该页是正式的平台清单。",
    "A 段说明清单的“正式性”：平台支持不是散落在代码里的偶然事实，而是集中登记、对外公布的清单。",
    "引文 B：页脚署“Last modified on May 8, 2026 by Li-Wen Hsu”，即由具名维护者定期修订。",
    "B 段说明清单的“制度性”：有专人维护、有修订日期，清单因此是活的制度文件，而非一次性快照。",
    "thesis 说“通用化意味着平台清单由制度维护，而非由代码偶然决定”——A 支持“清单存在”，B 支持“由人定期维护”。",
    "这一点必须辨析：“由制度维护”不等于“由委员会决议”；维护者可能是少数人，制度性体现在流程与载体，不在人数。",
    "换句话说，制度性 = 有公开载体 + 有维护责任人 + 有修订记录；三条齐备，才不靠代码偶然。",
    "从史学看，把平台清单从代码里“抽出”成一份公开文档，是通用化的关键一步：它让平台支持成为可讨论、可问责的对象。",
    "若没有这份清单，平台支持就只能从 GENERIC 配置与源码里反推，既费力又易误判。",
    "与 11.8.1／11.8.2 的分工：11.8.1 记档位表呈现，11.8.2 记留痕方式，本节记清单作为制度载体的性质。",
    "与 11.7.1／11.7.2 的分工：11.7.1 记 arm64 登场，11.7.2 记发行件组合，本节记平台治理的制度化。",
    "限度：两条只说清单的存在与维护，不含维护流程、评审机制与决策权的细节；那些须查 committer 文档。",
    "另一条限度：“制度维护”是编纂归纳，页面本身不宣示制度；判断须由载体＋责任人＋修订记录三者合推。",
    "小结：平台清单以正式文档形式存在（A）并由具名维护者定期修订（B），平台支持因此由制度而非代码偶然决定；决策流程须另证。",
    "制度化的意义还在“可问责”：清单公开，谁被降级、谁被除名都在明处，维护者须为排序负责。",
    "这与“代码偶然决定”形成对照：若平台支持散在源码里，某个 #ifdef 的增删就可能悄悄改变支持面，外人无从追。",
    "公开清单把这种“悄悄改变”变成“公开变更”，通用化因此不只是技术广度，更是治理的透明化。",
    "对用户，清单的存在本身就是一种承诺：能被列进清单的平台，才有稳定的支持预期；列不进的，用户心里有数。",
    "从工程学看，维护一份公开清单的成本不高，收益是治理透明与用户预期稳定——这是“制度大于偶然”的朴素体现。",
    "限度再补一条：清单的维护者署名（Li-Wen Hsu）是 release engineering 侧的人，说明清单归属发行工程而非内核组；归属本身也是制度信息。",
    "另需留意：制度化的清单仍可能滞后于代码实际支持面，二者须定期核对；清单是制度，代码是事实，两者不完全等同。",
    "对史学读者，“清单由制度维护”这一判断，落地为“有文档、有维护者、有修订日”三个可核事实，比抽象论断可靠。",
    "至此，清单的制度载体性质与限度都已交代；维护流程与决策权留待 committer 文档补证。",
    "还需补一点：制度化的清单也承担对外沟通的功能——厂商、下游、用户都据此判断“该不该在某平台上投入”。",
    "清单因此不只是一份内部文档，更是项目与外部世界之间的接口；它的公开性本身，就是通用化承诺的一部分。",
    "从长时段看，平台清单从“隐含在代码里”到“明写在页面上”，是项目从手工作坊走向可治理共同体的一个侧影。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b086）\n\n"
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


blk1 = [block("3920", bid, "CL-RM-%d" % cmin, "Platforms 页三列档位表逐版次留痕（i386 14→15 降 Unsupported）。", SRC1),
        block("3920", bid, "CL-RM-%d" % (cmin + 1), "Platforms 页 Unsupported 表末版列留痕（Alpha 6.4／pc98 11.4 等）。", SRC1)]
blk2 = [block("3920", bid, "CL-RM-%d" % (cmin + 2), "Platforms 页自界为“受支持平台清单”。", SRC1),
        block("3920", bid, "CL-RM-%d" % (cmin + 3), "Platforms 页页脚署具名维护者与修订日。", SRC1)]

write2(BASE + r"\11.8-主要平台更替与平台分级\11.8.2-档位变更的留痕法.md",
       "11.8.2", "11.8", "档位变更的留痕法",
       "档位变更以发行说明记录，记录方式保证可追溯。",
       "2026-12-11 g6-b086 以 Platforms 页（ref 3920，L3）填充；版本列与末版列留痕有据，载体为状态表非事件叙述",
       P1, q1, q2, blk1)
write2(BASE + r"\11.7-11.x：FreeBSD 从 PC Unix 走向真正的通用多平台操作系统\11.7.3-通用化的制度含义.md",
       "11.7.3", "11.7", "通用化的制度含义",
       "通用化意味着平台清单由制度维护，而非由代码偶然决定。",
       "2026-12-11 g6-b086 以 Platforms 页（ref 3920，L3）填充；清单存在与具名维护有据，决策流程须另证",
       P2, q3, q4, blk2)

c.close()
r.close()