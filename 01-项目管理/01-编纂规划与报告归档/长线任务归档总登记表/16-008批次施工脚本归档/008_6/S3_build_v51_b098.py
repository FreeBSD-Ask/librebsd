# -*- coding: utf-8 -*-
"""008-6 g6-b098 · V51 7.4.2／7.4.3／7.4.4／7.3.3 填充（吉祥物与制品民俗）。

源：dragonfly_mail——1335551（stuffed dragonfly，2003-07-24）、1368250（ANN: stuffed plush fred，2003-09-01）、
1426580（Song and Powered By，2004-06-25）、13805（The New Fred?，2003-07-17，已有 claim CL-RM-014676）。
新建 4 claim（A：玩偶提议；B：样品到货；C：渠道缺位；D：成员歌曲），7.3.3 复用既有 claim。
"""
import json
import os
import re
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V51.tsv"
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）"
TAG = "008-6-g6-b098"
SESSION = "DESKTOP-M5P610N:main-b098"
BATCH = "supp-V51-b098-008-6"
FLBATCH = "008-6-g6-b098-v51folk-20261212"
STAMP = "2026-12-12T17:40:00"
now = "2026-12-12 17:40:00"
DISC = "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

# ── raw_source 登记（四封邮件；幂等） ──
dm = duckdb.connect(r'03-原始史料库/11-邮件列表史料/04-dragonfly/duckdb/dragonfly_mail.duckdb', read_only=True)
import hashlib
SRC_META = {
    "1335551": ("2003-07-24", "ibotty"),
    "1368250": ("2003-09-01", "ibotty"),
    "1426580": ("2004-06-25", "Adrian Nida"),
    "13805": ("2003-07-17", "Joe Angerson"),
}
for mid, (d8, auth) in SRC_META.items():
    sid = "SRC-rowmine:dragonfly_mail.messages." + mid
    if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0]:
        print("raw_source 已存在", sid)
        continue
    row = dm.execute("select subject, body from messages where id=?", [mid]).fetchone()
    th = hashlib.sha256(row[1].encode()).hexdigest()
    c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
      title,source_type,carrier,source_layer,source_date,date_precision,author,first_hand,contemporary,
      acquired_at,acquisition_method,locator_kind,local_path,text_column,text_hash,revision,
      date_start,date_end,date_certainty,date_display)
      values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              [sid, "row_mine_db", "dragonfly_mail", "messages", mid, th, row[0],
               "mailing_list", "mail_archive", 1, d8, "day", auth, True, True,
               "2026-12-12", "mail2d_row_traversal", "db_text",
               "03-原始史料库/11-邮件列表史料/04-dragonfly/duckdb/dragonfly_mail.duckdb",
               "body", th, 1, d8, d8, "unknown", d8])
    print("raw_source 写入", sid)

# 取消息正文
dm = duckdb.connect(r'03-原始史料库/11-邮件列表史料/04-dragonfly/duckdb/dragonfly_mail.duckdb', read_only=True)


def body(mid):
    return dm.execute("select body from messages where id=?", [mid]).fetchone()[0]


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


t1 = body(1335551)
t2 = body(1368250)
t3 = body(1426580)
q1 = cut(t1, "i really like to see a stuffed (plush) dragonfly.", "i will happily order some for you too.")
q2 = cut(t2, "So i contacted Steiner, and asked for a stuffed mascot for DragonFlyBSD.",
         "The dragonfliy is about 27 cm (which should be about 11 inch) long and its\nwingspan is about 33 cm (13 inch).")
q3 = cut(t2, "as we do not have a -users list yet, I post this to -kernel in the hope, to\nreach all, that are interested.", "reach all, that are interested.")
q4 = cut(t3, "Having said that, I made a song", "users/developers/good guys would like.")

EVS = [
    (evs[0], "1335551", q1, "ibotty 提议定制毛绒蜻蜓：联系曾产 Beastie 与 Tux 的 Steiner 公司按 30 厘米订做，愿代收货。", 0.9),
    (evs[1], "1368250", q2, "ibotty 公告 Steiner 寄到 Fred 玩偶样品：约 27 厘米、翼展约 33 厘米。", 0.9),
    (evs[2], "1368250", q3, "因尚无 -users 列表，玩偶公告只能发到 -kernel。", 0.9),
    (evs[3], "1426580", q4, "Adrian Nida 自陈写歌供同好，并上传到自己站点。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "成员 ibotty 提议定制毛绒蜻蜓玩偶：联系曾生产 Beastie 与 Tux 的 Steiner 公司按 30 厘米订做，愿代收货并争取批量折扣。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "ibotty 公告 Steiner 已寄到 Fred 玩偶样品：长约 27 厘米、翼展约 33 厘米，造型据吉祥物图与 Joe Angerson 两版漫画。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "因尚无 -users 列表，玩偶公告只能发到 -kernel——标志与玩偶一类非技术议题无专用渠道。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "成员 Adrian Nida 自陈无音乐美术功底，仍为项目写歌并上传站点供评，另据吉祥物图做 Powered By 标志。", evs[3]),
]
for idx, (ev, mid, q, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-rowmine:dragonfly_mail.messages." + mid,
               "row_mine:dragonfly_mail.messages." + mid, q, "en", fact, "quote",
               {"1335551": "2003-07-24", "1368250": "2003-09-01", "1426580": "2004-06-25"}[mid],
               "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L4", "引文逐字自邮件档；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def blk(mid, cid, date_cn, summary):
    return ("<!-- ROW_MINE: dragonfly_mail.messages." + str(mid) + " -->\n"
            "**当事人自述**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V51 民俗制品批 b098）\n\n"
            + date_cn + "，" + summary + DISC + "\n")


JOBS = [
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.4-低仪式作为审美取向：标识与吉祥物的非正式状态\7.4.2-毛绒玩偶的自发制作.md",
     "7.4.2", "7.4", "毛绒玩偶的自发制作",
     "玩偶由成员自问自订、按量报价，创始人只作买主，未入官方制品序列。",
     "2026-12-12 g6-b098 以 2003 年玩偶两帖（ROW_MINE，L4）填充；发起、定制与样品的自制链有据",
     [blk(1335551, "CL-RM-%d" % cmin, "2003 年 7 月 24 日",
          "成员 ibotty 在列表中提议定制毛绒蜻蜓：他联系曾生产 Beastie 与 Tux 的 Steiner 公司，拟按 30 厘米规格订做，愿代为收货并争取批量折扣——玩偶的发起与定制完全由成员自办，无官方立项"),
      blk(1368250, "CL-RM-%d" % (cmin + 1), "2003 年 9 月 1 日",
          "同一位成员公告 Steiner 已寄到 Fred 玩偶样品：造型据吉祥物图与 Joe Angerson 的两版漫画，长约 27 厘米、翼展约 33 厘米——玩偶按成员订单制成实物，创始人不经手制作")],
     "SS-0011521", "V51.7.4.2"),
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.4-低仪式作为审美取向：标识与吉祥物的非正式状态\7.4.3-歌曲创作的成员个案.md",
     "7.4.3", "7.4", "歌曲创作的成员个案",
     "项目歌由成员自创并公开征评，检索所得仅此一例。",
     "2026-12-12 g6-b098 以 2004 年成员歌曲帖（ROW_MINE，L4）填充；自创、上站与公开征评有据",
     [blk(1426580, "CL-RM-%d" % (cmin + 3), "2004 年 6 月 25 日",
          "成员 Adrian Nida 自陈并无音乐与美术功底，却为 DragonFly 写了一首歌并上传到自己站点，同时用吉祥物 Fred 的图做了一个 Powered By 标志——项目歌由成员自创、公开供评，是民俗制品中检索到的唯一歌曲个案")],
     "SS-0011522", "V51.7.4.3"),
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.4-低仪式作为审美取向：标识与吉祥物的非正式状态\7.4.4-非技术议题的渠道缺位.md",
     "7.4.4", "7.4", "非技术议题的渠道缺位",
     "标志与玩偶一类议题无专用列表，只能寄于内核与缺陷列表之下。",
     "2026-12-12 g6-b098 以 2003 年玩偶公告帖（ROW_MINE，L4）填充；无 -users 列表、寄帖 -kernel 的渠道事实有据",
     [blk(1368250, "CL-RM-%d" % (cmin + 2), "2003 年 9 月 1 日",
          "玩偶公告开篇自陈：因尚无 -users 列表，只能把玩偶这类非技术消息发到 -kernel，希望借此触达所有感兴趣者——民俗议题没有专用渠道，只能寄身技术列表之下")],
     "SS-0011523", "V51.7.4.4"),
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.3-视觉与符号：标识与社区视觉文化\7.3.3-标识源件的按需提供.md",
     "7.3.3", "7.3", "标识源件的按需提供",
     "矢量与分层源件只按需索要，公开流通的是位图。",
     "2026-12-12 g6-b098 以 2003 年吉祥物投稿帖（ROW_MINE，L4，复用 claim CL-RM-014676）填充",
     [blk(13805, "CL-RM-014676", "2003 年 7 月 17 日",
          "漫画家 Joe Angerson 投稿吉祥物图时自陈：EPS 矢量件与带透明层的 Adobe Illustrator 10.0 源件可应索提供，公开帖子只附 GIF 位图——矢量与分层源件按需发放，公开流通的是位图")],
     "SS-0011516", "V51.7.3.3"),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")

made = 0
for path, sub, sec, title, thesis, note, blocks, uid, key in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: 7\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    made += len(cids)

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            m2 = re.search(r"dragonfly_mail\.messages\.(\d+)", blocks[0])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "row_mine", "ROW_MINE:dragonfly_mail.messages." + m2.group(1), cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("b098 完成：4 节 filled、5 ROW_MINE 块、claim 4、fill_link %d、exceptions 4" % made)
c.close()
dm.close()