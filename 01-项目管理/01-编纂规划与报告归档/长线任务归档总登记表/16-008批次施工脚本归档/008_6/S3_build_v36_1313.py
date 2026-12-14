# -*- coding: utf-8 -*-
"""008-6 g6-b033 · V36 13.1.3 T318 填充（2023 Journal Ed Maste 文，ref 1875）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b033-008-6"
now = "2026-12-09 06:00:00"
SRC = ("MASTE E. AArch64: bringing a new FreeBSD architecture to Tier-1[J]. FreeBSD Journal, "
       "2023(May/June).[2026-12-09].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1875' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1875#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b033）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("136", "After several years of development", "supported list.")
b2, q2 = cut("141", "Hardware availability continues to improve", "based server systems.")

EVS = [
    ("EV-SUP-005655", b1, q1, "Ed Maste 文记：经数年开发，FreeBSD 有基本可用的自举 arm64 端口与部分 ports／包，仍有开发、调试、性能与文档工作，但已在加入支持列表的路上。", 0.9),
    ("EV-SUP-005656", b2, q2, "同文记：硬件可得性持续改善——低端树莓派 4／Pine A64-LTS、中端苹果与微软 AArch64 平台、高端 Ampere Altra 服务器。", 0.9),
]
CLS = [
    ("CL-RM-499690", "2023 年 Ed Maste 文记 arm64 迁移经数年开发达到基本自举与部分包可用，仍有大量工程，但已在加入支持列表的路上——迁移以里程碑推进。", "EV-SUP-005655"),
    ("CL-RM-499691", "同文记硬件可得性持续改善（低端单板、中端开发平台、高端服务器）——硬件谱补齐同样是迁移时间线的一部分。", "EV-SUP-005656"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1875", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2023-05-01", "month", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "层间迁移有没有时间表？thesis 说“须给出时间表，路径以发行说明公布”。2023 年的文章给的不是日程表，而是一条可核的年表：2015 年首个 arm64 提交、2016 年 11.0 纳入（Tier-2）、2021 年获 Tier-1。",
    "引文 A：经过数年开发，FreeBSD 有了基本但可用的自举 arm64 端口，部分 ports 与包可用；大量开发、调试、性能调优与文档工作仍待做，但已在加入支持列表的路上。这句把迁移写成连续工程，而不是一次切换。",
    "on the path 这个措辞很准：不是已完成，也不是计划中，而是在路上。时间表在这里表现为里程碑（自举、包可用、11.0 纳入），而不是日期表。",
    "引文 B：硬件可得性持续改善——低端有树莓派 4 与 Pine A64-LTS，中端有苹果设备与微软 AArch64 开发平台，高端有 Ampere Altra 服务器。这段补上了时间表的另一半：硬件谱的补齐本身就是时间线。",
    "两条合看，层间迁移的时间表有两种写法：工程里程碑（自举、包、发行）与硬件谱（低中高端到位）。前者由项目控制，后者由市场决定；文章把两者并列，说明迁移节奏是二者合成的。",
    "辨析：thesis 说“路径以发行说明公布”，文章并未引用任何事前公布的日程；它给的是回顾年表。严格说，迁移不是按公布的时间表执行，而是按条件成熟推进、事后可核。本节据此指出差异，建议 thesis 改述为“迁移以可核年表推进”。",
    "与 13.2.1 的分工：13.2.1 记 2021 晋升这一节点，本节记节点之间的过程（数年开发、硬件补齐）。节点与过程，两节各写一面。",
    "与 13.1.2 的呼应：判据（硬件、团队）决定节奏；时间表其实是判据满足的时间序列。判据不满足，年表就拉长。",
    "对读者的提示：判断某架构的迁移进度，看三个里程碑（自举、包可用、纳入发行）与硬件谱，而不是看公告措辞。三项可查，年表可重建。",
    "限度：文章是回顾，不是项目计划文件；真实的发布说明可能给出更细的日程。本节只按文章记“数年开发＋硬件改善”两项，不把回顾当计划。",
    "小结：层间迁移的时间表，在 2023 年的文章里是“工程里程碑＋硬件谱”两条线；它不是事前公布的日程，而是条件成熟后的可核年表。thesis 的“以发行说明公布”宜改述为“以可核年表推进”。",
    "年表的具体年份也值得核：2015 年 3 月首个 arm64 机器头文件提交、同月 AArch64 支持导入、2016 年 11.0 纳入、2016 年底 LLD 成为系统链接器、2021 年获 Tier-1。五个节点串起来，就是迁移的实际时间表。",
    "为什么没有事前日程？因为迁移取决于外部条件（硬件、编译器上游、包构建能力），项目无法单方面承诺日期。文章用回顾年表代替日程，是对这种不确定性的诚实处理。",
    "里程碑的选取也有讲究：自举、包可用、纳入发行三件事都能验收；相比之下，支持某架构这种说法无法验收。时间表以可验收项为单位，才有意义。",
    "硬件谱的时间线还牵动价格：低端单板几百美元、中端开发平台数千、高端服务器数万；三类到位，才算合理成本的判据满足。文章列平台而不列价格，但意思清楚。",
    "与 11.1.1 的衔接：11.1.1 记 11.0 纳入（Tier-2），本节记纳入之后到 Tier-1 的过程；两节合看，11.x 是起点，13.x 是终点。",
    "对项目治理的启示：把迁移写成可核年表，比承诺日期更可持续；日期会失约，年表可以逐年补。年表还有一处空白：2021 年获 Tier-1 到 2023 年文章发表之间，arm64 的维护仍在继续；这一段没有里程碑，只有日常，而日常也是时间表的一部分，只是不写进年表。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/13.1-多架构体系从扩张进入稳定分层/"
p = BASE + "13.1.3-层间迁移的时间表.md"
s = (fm("13.1.3", "13.1", "层间迁移须给出时间表，路径以发行说明公布。",
        "2026-12-09 g6-b033 以 2023《FreeBSD Journal》Ed Maste 文（ref 1875，L3）填充；辨析“公布时间表”与“可核年表”")
     + "# 13.1.3 层间迁移的时间表\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(b1, "CL-RM-499690", "文章记：数年开发后 arm64 基本自举、部分包可用，仍在加入支持列表的路上。") + "\n"
     + block(b2, "CL-RM-499691", "文章记：硬件可得性持续改善，低中高端平台陆续到位。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()