# -*- coding: utf-8 -*-
"""008-6 g6-b102 · V54 4.4.1／4.4.2 Licklider《人机共生》(1960) 外部文献填充。

源：man.computer 清洁本 → ref 11609（学术记载 L4 当事人一手）。两 claim：可预期发展的定位／紧耦合远景及其边界。
取号、写 md、写库同一进程，规避 b101「先取号后跨工具写 md、号被他线抢占」之坑。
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
     + r"\4.4-学术与人工智能一代：McCarthy、Minsky、Perlis、Simon、Licklider")
TAG = "008-6-g6-b102"
SESSION = "DESKTOP-M5P610N:main-b102"
BATCH = "supp-V54-b102-008-6"
FLBATCH = "008-6-g6-b102-v54lick-20261213"
STAMP = "2026-12-13T05:00:00"
now = "2026-12-13 05:00:00"
CITE = "LICKLIDER J C R. Man-computer symbiosis[J]. IRE Transactions on Human Factors in Electronics, 1960, HFE-1: 4-11."
DISC = "引文按 L4 纪律：以上为当事人一手记载（作者本人 1960 年论文原文），具体技术结论仍须回核原文与同期一手材料，不应单独引为定论。"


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

# raw_source（ref 11609；幂等）
sid, pk = "SRC-ref:11609", "11609"
if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0] == 0:
    fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\1960_Licklider_man_computer_symbiosis.md"
    fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    ft_txt = r.execute("select content from fulltext where reference_id=?", [pk]).fetchone()[0]
    th = hashlib.sha256(ft_txt.encode()).hexdigest()
    title = r.execute("select title from reference where id=?", [pk]).fetchone()[0]
    c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
      title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
      first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
      legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
      date_start,date_end,date_certainty,date_display)
      values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
               "references", pk, fh, title, "academic_work", "web", 2,
               "source_tier=primary;status=active", "1960", "year", "J. C. R. Licklider",
               True, True, False, "https://man.computer/", "2026-12-13", "web_fetch_clean_text",
               "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/1960_Licklider_man_computer_symbiosis.md",
               "content", th, 1, "1960-03-01", "1960-03-01", "day", "1960-03"])
    print("raw_source 写入", sid)
else:
    print("raw_source 已存在", sid)


def blk(bid):
    row = r.execute("select id, block_content from fulltext_blocks where id=?", [bid]).fetchone()
    assert row is not None, bid
    return row[0], row[1]


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


_, t1 = blk("1686472")
_, t2 = blk("1686480")
q1 = cut(t1, "Man-computer symbiosis is an expected development", "electronic members of the partnership.")
q2 = cut(t2, "To think in interaction with a computer", "than is possible today.")

m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
c0, c1 = "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1)
for cid in (c0, c1):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs, "claims", c0, c1)

EVS = [
    (evs[0], "1686472", q1, "Licklider 把人与电子计算机的协同交互表述为一件可预期的发展（an expected development）。"),
    (evs[1], "1686480", q2, "Licklider 明言更紧的耦合“比今天所能做到的更紧”（than is possible today），紧耦合是远景、当时不可得。"),
]
for ev, bid, q, fact in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, sid, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "1960-03-01", "day", 0.95, now, now])
CLS = [
    (c0, "Licklider 把人机共生表述为“人与电子计算机协同交互中可预期的发展”（an expected development in cooperative interaction）。", evs[0]),
    (c1, "Licklider 明言人机紧耦合“比今天所能做到的更紧”（than is possible today），紧耦合是尚不可得的远景。", evs[1]),
]
WG = "引文逐字自原文；禁写成已然实现或必然到来"
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L4", WG, "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def dblock(bid, cid, summary):
    return ("<!-- DOC_MINE: ref11609#" + bid + " -->\n"
            "**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V54 外部文献补证批 b102）\n\n"
            + summary + "引文出处：" + CITE + "；" + DISC + "\n")


P1 = """# 4.4.1 共生构想的技术前提

4.4.1 问 Licklider 把人机共生放在什么位置上表述。答案在摘要的第一句：他没有把共生写成已经实现的系统，也没有写成纯粹的幻想，而是写成一件“可预期的发展”——在人与电子计算机的协同交互里，预期会到来、尚未到来的下一步。

引文 A 给出这一表述的总纲：

> Man-computer symbiosis is an expected development in cooperative interaction between men and electronic computers. It will involve very close coupling between the human and the electronic members of the partnership.

A 段的分量在“expected development”与“cooperative interaction”两处。前者把共生置于“预期”而非“既成”的位置，后者把它置于“协同交互”而非“机器取代”的框架。这与后来某些把人工智能读成替代论的路线不同：Licklider 设想的不是机器接管，而是人与机器各担其职的伙伴关系。

辨析之一：摘要紧接着把分工写清楚——人定目标、立假设、定标准、作评判，机器做那些为洞察与决策铺路的、可程式化的工作（men will set the goals… computing machines will do the routinizable work）。所以“共生”不是含糊的合并，而是有分工的耦合。

辨析之二：这是 1960 年的表述，早于 UNIX、更早于 BSD。它交代的是计算传统里的“人机分工”这一技术前提，而不是 BSD 本身的史事；本节属“环境前提”一类，收录理由见 4.5.4，本节只取其原文表述。

辨析之三：“预期”是作者的判断，不是史实的时间表。Licklider 自己给出的时间尺度是“in not too many years”，并列出实现它所需的前提（分时、存储、语言、输入输出）；把这些前提当成已具备，是对原文的误读。

与 4.4.2 的分工：4.4.1 讲定位——共生被摆在“可预期发展”的位置；4.4.2 讲远景的边界——那条“紧耦合”的路当时走不通。定位与边界两问分开。

与 4.5.4 的分工：4.5.4 处理“为何收录与 BSD 无直接往来者”，本节给该前提的原文；前者是收录口径，后者是史料本身。

限度：本节只据摘要一句与随后的分工句，不展开论文其余部分（时间动作分析、记忆组织、语言问题）。一篇 1960 年论文不足以概览人机交互全史，引用时须带上“1960 年”的时点。

对本书的意义（编纂说明）：BSD 所处的计算传统，正是 Licklider 设想的“人机协同”这一脉络；操作系统的交互式分时，是人机接口的物质基础。但本节不代 BSD 史作因果论证——BSD 是否、在多大程度上实现了这一设想，须由 BSD 自身史料另证。

小结：人机共生在 Licklider 笔下是“人与电子计算机协同交互中可预期的发展”，有分工、有前提、尚未到来；这四个限定，是本节取用的全部内容。

> Man-computer symbiosis is an expected development in cooperative interaction between men and electronic computers. It will involve very close coupling between the human and the electronic members of the partnership.

""" + dblock("1686472", c0, "Licklider《人机共生》摘要首句：共生是人与电子计算机协同交互中可预期的发展。") + "\n"

P2 = """# 4.4.2 紧密耦合的设想与边界

4.4.2 问 Licklider 的“紧耦合”是远景还是现实。答案是远景，且他本人明确承认当时做不到。摘要已说共生“将涉及人与机器成员之间非常紧密的耦合”（very close coupling），但“将涉及”是未来时；到正文，他把这道边界说得更直白。

引文 A 给出紧耦合作为远景、且当时不可得的那句话：

> To think in interaction with a computer in the same way that you think with a colleague whose competence supplements your own will require much tighter coupling between man and machine than is suggested by the example and than is possible today.

A 段有两处关键词：一处是 tighter coupling——耦合要“更紧”；一处是 than is possible today——比“今天所能做到的”更紧。两个词合读，紧耦合就是一条尚未走通的路：目标是紧，现状是不够紧。把“紧耦合”读成当时的实然，等于抹掉作者自己画的这条界线。

辨析之一：他不只承认机器不够紧，还承认机器与程序都还没有。第五节开篇即言“上一节暗中假定的数据处理设备并不存在，计算机程序也还没有写出来”（The data-processing equipment tacitly postulated in the preceding section is not available. The computer programs have not been written.）。这是“承认当时机器能力不足”最硬的文本依据——不是委婉保留，是直陈阙如。

辨析之二：正因为边界清楚，他随后才列出实现共生的前提（分时、存储部件、存储组织、编程语言、输入输出设备）。列前提这一动作本身，就说明他并不认为这些东西在 1960 年已经具备。

辨析之三：“远景”不等于“空想”。Licklider 给出的是方向（更紧的耦合）加前提（五类技术），而非具体指标；把“紧耦合”拆成接口、时延、共享内存等工程参数，是后人补的，原文未给。

与 4.4.1 的分工：4.4.1 讲定位（可预期的发展），4.4.2 讲边界（紧耦合尚不可得）；一者为“会来”，一者为“还没来”，两问不可混。

与第 2 章（记录者）的分工：本章第 2 章记 BSD 共同体的记录者与传播者，本节记一位与 BSD 无直接往来、却提出环境前提的学者；人物条的行动与位置取材规范见 4.1.4。

限度：本节只据正文一句“tighter coupling… than is possible today”与第五节开篇“not available”一处；“紧耦合”的技术细节原文未给，本节不代其补。

对本书的意义（编纂说明）：BSD 的交互式分时传统，可视为朝“紧耦合”方向的一次工程推进；但推进到何种程度，须由 BSD 自身的分时、调度与终端史料另证，不能拿 1960 年的设想当作 BSD 的成就来写。

小结：Licklider 的紧耦合是远景，边界由他自己划下——比今天所能做到的更紧，而当时的设备与程序都还没有；这既是设想的雄心，也是它的限度。

> To think in interaction with a computer in the same way that you think with a colleague whose competence supplements your own will require much tighter coupling between man and machine than is suggested by the example and than is possible today.

""" + dblock("1686480", c1, "Licklider 明言人机紧耦合“比今天所能做到的更紧”（than is possible today），紧耦合是尚不可得的远景。") + "\n"

JOBS = [
    (B + r"\4.4.1-共生构想的技术前提.md", "4.4.1", c0, "SS-0012321", "V54.4.4.1",
     "人机共生被表述为人与计算机协同交互中可预期的发展。",
     P1, [("11609", c0, "1686472")]),
    (B + r"\4.4.2-紧密耦合的设想与边界.md", "4.4.2", c1, "SS-0012322", "V54.4.4.2",
     "构想以人脑与机器的紧耦合为远景，同时承认当时机器能力不足。",
     P2, [("11609", c1, "1686480")]),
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
    fm = ("---\nstatus: filled\nvolume: 54\nchapter: 4\nsection: 4.4\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  〔溯源：旧编号 05-V18 C348 §348.3〕\n"
          "  2026-12-13 g6-b102 以 Licklider《人机共生》（1960，ref 11609，清洁本，L4 当事人一手）填充；署名原文可核\n---\n")
    s = fm + body + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])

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
                          "supp-V54-b102", "supplemented", "DOC_MINE ref%s#%s：%s" % (ref, bid, path[len("05-卷册大纲/"):-3])]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
c.close()
r.close()
print("b102 完成：2 节 filled、2 块、claim 2、fill_link 2、exceptions 2、supplement 2")