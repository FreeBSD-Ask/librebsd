# -*- coding: utf-8 -*-
"""008-6 g6-b094 · V51 回映后 T318 填充（2.2.2／2.4.4／2.4.5／3.1.1）。

依据：U-12 试点（b091／b092，回映率约 25%）＋ykla 2026-12-12 选“试点回映＋退池”。
块体：ROW_MINE（邮件一手自述，L4），与 V51 既有 2026-09-14 战役块体同形。
"""
import os
import re
import duckdb

ROOT = r"D:\librebsd"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V51.tsv"
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）"
BATCH = "008-6-g6-b094-v51remap-20261212"
STAMP = "2026-12-12T14:30:00"
DISC = "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。"


def blk(src, cid, date_cn, summary):
    return ("<!-- ROW_MINE: " + src + " -->\n"
            "**当事人自述**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V51 回映批 b094）\n\n"
            + date_cn + "，" + summary + DISC + "\n")


JOBS = [
    # (path, sub, sec, title, thesis, note, blocks, uid, key, row_ref)
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.2-设计信条的代码证据：LWKT 与锁策略所体现的工程取向\2.2.2-锁层级与死锁的规避.md",
     "2.2.2", "2.2", "锁层级与死锁的规避",
     "允许任意顺序取令牌，死锁风险由阻塞即释放化解。",
     "2026-12-12 g6-b094 以 1999 年 freebsd-hackers 邮件（ROW_MINE，L4，CL-RM-489613）回映填充；属前 DragonFly 时期的锁策略表述",
     [blk("freebsd-hackers.messages.2626111", "CL-RM-489613", "1999 年 12 月 6 日",
          "Dillon 在审阅 vfs_bio 与 NFS 集群提交时指出一处可立即修正的问题：对 holdbp 取 BUF_LOCK 用了 LK_EXCLUSIVE，他建议改取非阻塞锁，拿不到锁时退避 gap 机制而不保存缓冲，否则会在别处造成死锁——这是其锁策略中“宁可释放、不可阻塞他人”取向的早期表述")],
     "SS-0011310", "V51.2.2.2", "ROW_MINE:freebsd-hackers.messages.2626111"),
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.4-工程审美：简化机制与长期维护之间的取舍\2.4.4-重构而非补丁的偏好.md",
     "2.4.4", "2.4", "重构而非补丁的偏好",
     "对旧子系统倾向重写，避免补丁层积成新的历史包袱。",
     "2026-12-12 g6-b094 以 2004 年 CAPS 就绪邮件（ROW_MINE，L4，CL-RM-014690）回映填充",
     [blk("dragonfly_mail.messages.19539", "CL-RM-014690", "2004 年 4 月 24 日",
          "Dillon 宣布 CAPS 的客户端／服务端 IPC 模型与结构编解码 API 全部就绪，规划以此替换 getpwnam 家族（getpwent／getpwuid／getgrent／getgrnam 等），让 libc 经 IPC 服务查询、失败时回退到直读平面文件——以整体替换而非逐点修补旧接口，是“重构而非补丁”偏好的直接证据")],
     "SS-0011324", "V51.2.4.4", "ROW_MINE:dragonfly_mail.messages.19539"),
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.4-工程审美：简化机制与长期维护之间的取舍\2.4.5-共同体自述中的创新取向.md",
     "2.4.5", "2.4", "共同体自述中的创新取向",
     "共同体自述以开放与创新精神自许，把耐心与实验视为取向的一部分。",
     "2026-12-12 g6-b094 以 2003／2010 年吉祥物与 logo 邮件（ROW_MINE，L4，CL-RM-014664／014677／014678）回映填充",
     [blk("dragonfly_mail.messages.10274", "CL-RM-014664", "2010 年 9 月 23 日",
          "Joe Talbott 为 dloader 新引导界面加回吉祥物 Fred 的 ASCII 艺术，Dillon 试用后以一句“commit the beast”拍板入库——吉祥物与视觉标识在技术决策里获准进入，是共同体自述其取向的物证"),
      blk("dragonfly_mail.messages.13818", "CL-RM-014677", "2003 年 7 月 18 日",
          "Dillon 评价 Joe Angerson 提交的新 logo 比先前的“狂野”方案更接近 Art-Deco 风格，两者虽都好——审美判断以风格词汇公开表达，属共同体自述的取向"),
      blk("dragonfly_mail.messages.13825", "CL-RM-014678", "2003 年 7 月 19 日",
          "Dillon 宣布 Logo.gif 正式启用并挂上官网，另一方案存入 save 目录备用——logo 的启用与备选存档构成共同体视觉身份的一次正式落定")],
     "SS-0011325", "V51.2.4.5", "ROW_MINE:dragonfly_mail.messages.13825"),
    (B + r"\第3章-共同体与治理文化：核心维护模式与小规模项目结构\3.1-组织结构的文化含义：单一维护者模式的信任基础\3.1.1-无资格审核的准入成例.md",
     "3.1.1", "3.1", "无资格审核的准入成例",
     "投稿不设资格审查，进入门槛由技术难度而非身份决定。",
     "2026-12-12 g6-b094 以 2009 年 mount_hammer 补丁邮件（ROW_MINE，L4，CL-RM-014654）回映填充",
     [blk("dragonfly_mail.messages.10079", "CL-RM-014654", "2009 年 10 月 21 日",
          "Jan Lentfer 提交 mount_hammer 报错详细化补丁，自陈“多年未写 C，请轻些”（My first C coding in years, please be gentle）——新人或久未编码者的首个补丁直接进入讨论，无资格审查环节，进入门槛由补丁内容而非身份决定")],
     "SS-0011344", "V51.3.1.1", "ROW_MINE:dragonfly_mail.messages.10079"),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")

made = 0
for path, sub, sec, title, thesis, note, blocks, uid, key, row_ref in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: " + sec.split(".")[0] + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    assert len(cids) == len([b for b in blocks]), (path, cids)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", BATCH, STAMP])
    made += len(cids)

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "row_mine", row_ref, cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("b094 完成：4 节 filled、%d ROW_MINE 块、fill_link %d、exceptions 4" % (sum(len(j[6]) for j in JOBS), made))