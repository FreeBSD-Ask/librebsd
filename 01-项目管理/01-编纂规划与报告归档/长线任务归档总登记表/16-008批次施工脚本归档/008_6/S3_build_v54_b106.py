# -*- coding: utf-8 -*-
"""008-6 g6-b106 · V54 4.3.3（SPARC/Sun-4 1987）／4.3.5（买方取向）AT&T-Sun 1987 联合新闻稿填充。

源：ref 5432（1987-10-19 AT&T/Sun SVR4+SPARC 联盟新闻稿，TUHS 转录；clean）。学术记载 L3。
4.3.3 → block 1057588；4.3.5 → block 1057587。取号、写 md、写库同一进程。
"""
import hashlib
import json
import os
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V54.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V54.tsv"
B = (ROOT + r"\05-卷册大纲\第54卷-BSD 社区与相关领域人物志（1969–2026）"
     + r"\第4章-与 BSD 有可证接点的相关领域人物"
     + r"\4.3-小型机与工作站一代：de Castro、Bechtolsheim、McNealy")
TAG = "008-6-g6-b106"
SESSION = "DESKTOP-M5P610N:main-b106"
BATCH = "supp-V54-b106-008-6"
FLBATCH = "008-6-g6-b106-v54sparc-20261213"
STAMP = "2026-12-13T06:15:00"
now = "2026-12-13 06:15:00"
CITE = "AT&T/SUN JOINT PRESS RELEASE (1987-10-19). The AT&T/Sun UNIX System V and SPARC alliance[R/OL]. 转录于 TUHS mailing list (Rob Gingell)."
DISC = "引文按 L3 纪律：以上为公开文献记载（1987 年联合新闻稿，TUHS 转录），厂商陈述带营销立场，买方取向亦为厂商转述，须标、不得单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "2"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 1, (cmin, cmax)
print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)


def cut(bid, a, b):
    bc = r.execute("select block_content from fulltext_blocks where id=?", [bid]).fetchone()[0]
    i = bc.index(a)
    j = bc.index(b, i) + len(b)
    q = bc[i:j]
    assert q in bc and "\ufffd" not in q and "\u00ad" not in q
    return q


q1 = cut("1057588", "Sun markets the Sun-4", "Cassoni said.")
q2 = cut("1057587", "Customers are demanding freedom of choice", "only the UNIX system can meet,")

m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
c0, c1 = "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)
for cid in (c0, c1):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs, "claims", c0, c1)

BID1, BID2 = "1057588", "1057587"
EVS = [
    (evs[0], BID1, q1, "1987 年新闻稿载 Sun 把基于 SPARC 的 Sun-4 工作站推入产品线，AT&T 随后宣布把 SPARC 计算机加入其产品线。"),
    (evs[1], BID2, q2, "同一新闻稿明言买方要求“自由选择、易获取新技术——唯有 UNIX 能满足”，开放标准被作为买方取向写入。"),
]
for ev, bid, q, fact in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:5432", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "1987-10-19", "day", 0.9, now, now])
CLS = [
    (c0, "1987 年 Sun 把基于 SPARC（RISC）的 Sun-4 工作站推入产品线，AT&T 宣布把 SPARC 计算机加入其产品线，RISC 进入工作站商品目录。", evs[0]),
    (c1, "1987 年联合新闻稿把“买方要求自由选择、易获取新技术——唯有 UNIX 能满足”写为开放系统标准的买方取向。", evs[1]),
]
WG = "引文逐字自原文；禁写成已然实现或必然到来"
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", WG, "supported", "supplement:" + BATCH,
               "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def dblock(bid, cid, summary):
    return ("<!-- DOC_MINE: ref5432#" + bid + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V54 外部文献补证批 b106）\n\n"
            + summary + "引文出处：" + CITE + "；" + DISC + "\n")


P1 = """# 4.3.3 SPARC 随 Sun-4 进入产品线（1987）

4.3.3 问：Sun 何时把 RISC 微处理器推进产品线。答案在 1987 年 10 月 19 日 AT&T 与 Sun 的联合新闻稿里——Sun 把基于 SPARC 的 Sun-4 超级工作站推向市场，AT&T 随后宣布把 SPARC 计算机加入自己的产品线。

引文 A 给出这一进入产品线的明文：

> Sun markets the Sun-4 supercomputing workstation, which is based on a SPARC implementation from Fujitsu. "AT&T will add SPARC-based computers to its product line," Cassoni said.

A 段是供给侧的事实记录：Sun-4 是基于 SPARC（一种由 Sun 设计、授权富士通等生产的 RISC 架构）的工作站；AT&T 亦宣布把 SPARC 计算机加入产品线。RISC 因此从架构变为可采购的商品，进入 1987 年的服务器与工作站目录。

辨析之一：SPARC 是 RISC。同一份新闻稿里，McNealy 把 UNIX 称为“唯一能 riding RISC 技术曲线的环境”，并把“SPARC 架构正捕获业界广泛兴趣”挂在嘴边；SPARC 被定位为“对专有计算环境的强力开放替代”。这是 SPARC 与 RISC 绑定、并被赋予“开放替代”含义的同一文本。

辨析之二：平台分阶段实现。新闻稿记明“新平台分阶段创建”：到 1988 年 6 月 Sun 推出符合 AT&T System V Interface Definition 的 SunOS，1989 年 AT&T 提供并入 Berkeley 4.2 与 SunOS 特性的 UNIX System V。也就是说，1987 年宣布的是平台与方向，商品落地跨 1988—1989。

辨析之三：与 4.3.5 的分工。4.3.3 记“SPARC/Sun-4 进入产品线”（供给侧的商品事实），4.3.5 记“买方对开放标准的取向”（需求侧）；一为厂商把 RISC 推上货架，一为买方要求开放标准，两节各记一面。

与 4.3.1 的分工：4.3.1 记工作站厂商以低成本机器配 UNIX 起步的产业路径，本节记 Sun/SPARC 这一具体 RISC 进入产品线的节点。

限度：本节只据 1987 年 10 月 19 日这一则新闻稿；SPARC 后续版本、性能、授权厂商的扩散不在本节展开，引用时须带“1987 年”时点。

对本书的意义（编纂说明）：SPARC 是 Sun 工作站传统与 BSD 可移植性讨论的一处接点——但本节只记 SPARC/UNIX 联盟进入产品线的史实，不代 BSD 史作因果论证。

小结：1987 年 Sun 把基于 SPARC（RISC）的 Sun-4 工作站推入产品线、AT&T 宣布把 SPARC 计算机加入产品线，RISC 由此进入工作站商品目录；这是一则可引的供给侧事实记录，与需求侧的开放取向（见 4.3.5）分属两面。

> Sun markets the Sun-4 supercomputing workstation, which is based on a SPARC implementation from Fujitsu. "AT&T will add SPARC-based computers to its product line," Cassoni said.

""" + dblock(BID1, c0, "1987 年新闻稿载 Sun 把基于 SPARC 的 Sun-4 工作站推入产品线，AT&T 宣布把 SPARC 计算机加入其产品线。") + "\n"

P2 = """# 4.3.5 开放系统标准的买方取向

4.3.5 问：买方对开放系统标准的态度如何体现。答案在同一份 1987 年联合新闻稿里被直接写为厂商陈述——买方要求“自由选择、易获取新技术”，而这唯有 UNIX 能满足。

引文 A 给出这一买方取向的明文：

> Customers are demanding freedom of choice and easy access to new technology--needs that only the UNIX system can meet," said Cassoni.

A 段是需求侧的明确陈述：把“自由选择”（freedom of choice）与“易获取新技术”当作买方的核心诉求，并把 UNIX 指为满足此诉求的唯一环境。开放标准在此不是抽象理念，而是被表述为买方愿意为之买单的需求。

辨析之一：与专有环境相对照。同一份新闻稿把 SPARC＋UNIX System V＋ABI 称为“对专有计算环境的强力开放替代——那种环境实际上抑制创新与发展”。于是“开放”被置于“专有”的对立面，买方取向被具体化为“要开放、不要封闭”。

辨析之二：须标厂商立场。这是 AT&T 与 Sun 的新闻稿，Cassoni 与 McNealy 的陈述是厂商话术，服务于把 UNIX System V 与 SPARC 推向市场；“买方取向”是厂商转述的需求，不是独立市场调查。引用时须标为厂商陈述。

辨析之三：与 4.3.3 的分工。4.3.5 记需求侧（买方取向），4.3.3 记供给侧（SPARC/Sun-4 进产品线）；两者同源于这则新闻稿，但一为“买方要什么”，一为“厂商推什么”，须分开记。

限度：本节只据 1987 年 10 月 19 日这则新闻稿的厂商陈述；买方取向的独立证据（市场调研、第三方评测）不在本节，引用时不得把厂商转述当作独立调查结果。

对本书的意义（编纂说明）：这则新闻稿示范了“开放系统标准”如何在 1987 年被厂商表述为买方需求；它与 BSD 日后对开放、可移植、标准化的强调在结构上相呼应，但呼应只是结构相似，不是史事承接。

小结：1987 年联合新闻稿把“买方要求自由选择、易获取新技术——唯有 UNIX 能满足”写为开放系统标准的买方取向，并与专有环境相对照；这是厂商转述的需求陈述，与 SPARC 进产品线（见 4.3.3）分属供需两面。

> Customers are demanding freedom of choice and easy access to new technology--needs that only the UNIX system can meet," said Cassoni.

""" + dblock(BID2, c1, "同一新闻稿明言买方要求“自由选择、易获取新技术——唯有 UNIX 能满足”，开放标准被作为买方取向写入。") + "\n"

JOBS = [
    (B + r"\4.3.3-SPARC 随 Sun-4 进入产品线（1987）.md", "4.3.3", c0, "SS-0012318", "V54.4.3.3",
     "1987 年 Sun 率先在产品线采用 RISC 微处理器，把基于 SPARC 的 Sun-4 工作站推入市场。",
     P1, [("5432", c0, "1057588")]),
    (B + r"\4.3.5-开放系统标准的买方取向.md", "4.3.5", c1, "SS-0012320", "V54.4.3.5",
     "买方开始看重多厂商支持的开放系统标准，1987 年新闻稿将其表述为买方诉求。",
     P2, [("5432", c1, "1057587")]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

for path, sub, cid, uid, key, thesis, body, sups in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 54\nchapter: 4\nsection: 4.3\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  〔溯源：旧编号 05-V18 C348 §348.3〕\n"
          "  2026-12-13 g6-b106 以 AT&T/Sun 1987-10-19 联合新闻稿（ref 5432，TUHS 转录，L3）填充；卖方/买方话术均带厂商立场，须标\n---\n")
    open(path, "w", encoding="utf-8", newline="\n").write(fm + body + "\n")
    print("wrote", os.path.basename(path))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""", [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:" + sups[0][0], cid
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    for ref, ccid, bid in sups:
        sup += "\t".join([key, "corpus_gap", ref, ccid, "academic_work", "primary", "D2",
                          "supp-V54-b106", "supplemented", "DOC_MINE ref%s#%s：%s" % (ref, bid, path[len("05-卷册大纲/"):-3])]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
c.close()
r.close()
print("b106 完成：2 节 filled、2 块、claim 2、fill_link 2、exceptions 2、supplement 2")