# -*- coding: utf-8 -*-
"""008-6 g6-b031 · V36 13.1.2 T318 填充（2023 Journal Ed Maste 文，ref 1875）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b031-008-6"
now = "2026-12-09 04:00:00"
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
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b031）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("135", "Tier-1 status also covers some implicit characteristics", "with a reasonable cost.")
b2, q2 = cut("140", "Bringing a new architecture", "FreeBSD project.")
b3, q3 = cut("141", "AArch64 started with some notable gaps", "mid-late 2010s.")

EVS = [
    ("EV-SUP-005648", b1, q1, "Ed Maste 文记：Tier-1 含隐含条件如硬件可得性；项目不明确要求广泛可得或流行，但实践上要求多种硬件平台存在且成本合理。", 0.9),
    ("EV-SUP-005649", b2, q2, "同文记：把新架构带到 Tier-1 需要项目内多个团队的支持与同意。", 0.9),
    ("EV-SUP-005650", b3, q3, "同文记：AArch64 起步时硬件有明显缺口，尤其缺中端（中价）开发与移植平台，2010 年代中后期选择很少。", 0.9),
]
CLS = [
    ("CL-RM-499683", "2023 年 Ed Maste 文记 Tier-1 的隐含判据是硬件可得性：项目不明确要求平台广泛可得或流行，但实践上要求多种硬件平台存在且成本合理。", "EV-SUP-005648"),
    ("CL-RM-499684", "同文记把新架构带到 Tier-1 需要 ports、包管理、安全、release engineering、core 等多团队支持与同意——判据的合成是组织协商。", "EV-SUP-005649"),
    ("CL-RM-499685", "同文记 AArch64 起步时缺中端开发与移植平台，2010 年代中后期选择很少——硬件谱缺口直接影响晋升节奏。", "EV-SUP-005650"),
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
    "分层判据是什么？thesis 说“用户规模与维护成本合成”，2023 年的文章给了更细的答案：Tier-1 有一组隐含条件，首先是硬件可得性。",
    "引文 A：Tier-1 还覆盖一些隐含特征，如硬件可得性；FreeBSD 并不明确要求 Tier-1 平台广泛可得或流行，但实践中要求存在多种硬件平台且成本合理。",
    "这句对 thesis 是个修正：文章明确说不要求流行，所以“用户规模”不是官方判据；实践中的判据是“硬件多样＋成本合理”。本节因此把判据改述为可得性与维护成本，并在辨析里说明与 thesis 的差异。",
    "为什么硬件重要？因为 FreeBSD 靠社区与厂商共同维护硬件支持；没有多样的硬件，测试与驱动的覆盖面就上不去。硬件是判据的物化形式。",
    "引文 B：把新架构带到 Tier-1 需要项目内多个团队的支持与同意。文章随后列出 ports、包管理、安全、release engineering、core 五个团队。",
    "这段说明判据的合成不是抽象加权，而是组织协商：每个团队都要点头，任何一个否决都能让晋升停下。维护成本由此变成可操作的门槛。",
    "引文 C：AArch64 起步时硬件有明显缺口，尤其是中端（中价）开发与移植平台；2010 年代中后期选择很少。",
    "中端缺口是判据的现实注脚：高端服务器能建包，低端板子能测试，但没有中端开发机，移植者就没有日常工作平台。硬件谱的完整性因此是 Tier-1 的隐含条件。",
    "与 13.1.1 的分工：13.1.1 记三层定义与四项保证，本节记判据如何合成（硬件加团队）与档位如何落地。两节合看，分层从“是什么”走到“怎么判”。",
    "与 13.2.1 的关系：arm64 的晋升年表（2016 目标、2021 正式）可以用本节判据解释——硬件谱补齐与团队同意都花了时间。",
    "限度：文章没有给判据的权重或打分表，也没有说用户规模如何计入；本节只按文章记“硬件可得性＋团队同意”两项，不代拟公式。",
    "小结：分层判据在 2023 年的文章里是两条：硬件可得性与合理成本、项目内多团队同意。thesis 的“用户规模”与文章“不要求流行”有出入，已在辨析中标出；档位的实质是维护成本与承诺的合成。",
    "判据的合成还有一个时间维度：硬件谱是变化的，2010 年代中后期缺中端，2020 年代才补齐；同一套判据在不同年份会给出不同答案，这就是档位随版次微调的来源。",
    "团队同意的具体分工也值得记：release engineering 管制品与测试硬件，安全团队管源码与二进制更新，ports 与包管理管包集合，core 管协调与宣布。五项各有可验收的产出。",
    "为什么用户规模不是判据？文章的逻辑是：FreeBSD 不要求平台流行，因为流行度无法由项目控制；项目能控制的是硬件支持与包构建。判据因此落在可控项上。",
    "这与 13.1.1 的四项保证形成闭环：保证是承诺的内容，判据是承诺的前提；先有硬件与团队，才谈得上制品与安全支持。",
    "对读者而言，判据的启示是：看一个架构的档位，不要看宣传，要看硬件谱、包构建与团队名单；三项都能查。判据也会反噬：平台若长期缺硬件与团队，档位下调直至退出；15.7 的 32 位退役就是判据的另一面，档位因此不是终身制，须随条件变化逐版本复核。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/13.1-多架构体系从扩张进入稳定分层/"
p = BASE + "13.1.2-分层的判据与档位.md"
s = (fm("13.1.2", "13.1", "分层判据由用户规模与维护成本合成，档位随版次微调。",
        "2026-12-09 g6-b031 以 2023《FreeBSD Journal》Ed Maste 文（ref 1875，L3）填充")
     + "# 13.1.2 分层的判据与档位\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block(b1, "CL-RM-499683", "文章记：Tier-1 隐含硬件可得性，不要求流行但要求多样与合理成本。") + "\n"
     + block(b2, "CL-RM-499684", "文章记：晋升 Tier-1 需多团队支持与同意。") + "\n"
     + block(b3, "CL-RM-499685", "文章记：AArch64 起步缺中端开发平台，2010 年代中后期选择很少。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()