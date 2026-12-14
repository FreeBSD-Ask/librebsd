# -*- coding: utf-8 -*-
"""008-6 g6-b057 · V36 14.5.1／14.5.2 T318 填充（14.0 注记 ref 11502 后台检查与快照段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b057"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b057-008-6"
now = "2026-12-09 23:30:00"
SRC = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("It is now possible to perform background file system checks using a snapshot on UFS file systems running with journaled soft updates.",
         "with journaled soft updates.")
q2 = cut("Superblocks, cylinder group maps, and inodes have had check hashes added to detect corruption.",
         "than just the magic number check done previously.")
q3 = cut("It is now possible to take snapshots on UFS filesystems when running with journaled soft updates.",
         "(In previous releases UFS snapshots were incompatible with journaled soft updates.)")
q4 = cut("The libufs(3) library has been updated to include these checks so that they are now done by all the filesystem utilities.",
         "so it is now available in the kernel loader as well as all the filesystem utilities.")

EVS = [
    (evs[0], "14.0 说明记：现在可以在运行日志化软更新（journaled soft updates）的 UFS 文件系统上使用快照执行后台文件系统检查。", 0.9),
    (evs[1], "14.0 说明记：超级块、柱面组映射与 inode 已加入校验哈希以检测损坏；对超级块（120）与柱面组（20）的检查远比此前仅查魔数更为广泛。", 0.9),
    (evs[2], "14.0 说明记：现在可以在运行日志化软更新的 UFS 文件系统上取快照，因而可在运行中的文件系统上做后台转储，转储通过 dump(8) 的 -L 选项请求；此前 UFS 快照与日志化软更新不兼容。", 0.9),
    (evs[3], "14.0 说明记：libufs(3) 已更新以纳入这些检查，故所有文件系统工具都会执行；寻找备用超级块的代码已从 fsck_ffs(8) 移入共享文件，内核 loader 与所有文件系统工具均可使用。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 UFS 可在日志化软更新下用快照做后台文件系统检查——停机窗口的压缩以“快照＋后台”取代了独占式检查。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记超级块、柱面组映射与 inode 加入校验哈希，检查范围从魔数扩展到 120 项／20 项——检查的成本与覆盖面同步上升，可靠性以算力换得。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记日志化软更新下可取快照、可做后台转储（dump -L）——维护手法从“停机备份”转为“在线快照”，此前的不兼容限制已解除。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 libufs(3) 纳入检查、备用超级块代码移入共享文件——检查能力下沉到库层，工具与 loader 共用同一实现。", evs[3]),
]
for idx, (ev, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid,
               [q1, q2, q3, q4][idx], "en", fact, "quote", "2023-11-20", "day", conf, now, now])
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
    "14.5 讲文件系统维护逐渐脱离停机窗口；14.5.1 问后台检查为什么在 14.0 才成为可用能力。14.0 的说明给了条件与前提。",
    "引文 A：现在可以在运行日志化软更新的 UFS 文件系统上使用快照执行后台文件系统检查。",
    "这一句的要害在“日志化软更新＋快照”两个条件：检查不再是独占式离线操作，而是基于某一时刻的一致映像在后台进行。",
    "引文 B：超级块、柱面组映射与 inode 已加入校验哈希；对超级块（120）与柱面组（20）的检查远比此前仅查魔数更为广泛。",
    "B 段解释了为什么值得做后台检查：检查本身变贵了。120 项超级块检查与 20 项柱面组检查，远超只验证魔数的旧做法。",
    "thesis 说“14.0 允许在日志化软更新下后台执行 UFS 检查”——A 直接支持；“允许”一词提示这是此前不可行的组合，B 给出其代价。",
    "这里有一个容易被忽略的因果：检查越彻底，停机检查的窗口越长；后台化不是锦上添花，而是更重的检查得以可行的前提。",
    "日志化软更新的角色也值得说明：它保证文件系统在任意时刻处于可恢复状态，快照因此可以代表一个一致点；没有这一层，后台检查的结论不可信。",
    "快照的角色是“时间冻结”：检查针对快照，不针对活动文件系统；活动系统的写入不会让检查结果失效。",
    "三者合起来才成立：软更新提供一致性，快照提供时间点，后台提供并行；缺任何一项，在线检查都不成立。",
    "对运维，这意味着维护窗口可以缩短甚至取消：检查在后台跑，业务不中断，代价是检查期间的系统负载。",
    "对史料学，这一条的价值在于条件齐全：说明不只说“可以后台检查”，还说了“在日志化软更新下、用快照”，可核可复现。",
    "与 14.5.2 的分工：本节记检查（fsck 侧），14.5.2 记备份（dump 侧）；两者都建立在快照之上。",
    "与 14.5.3 的呼应：停机窗口的压缩幅度，最终要靠这类后台能力来计量。",
    "限度：说明未给检查耗时与负载数据；“可用”不等于“无代价”，实际影响须以实测为准。",
    "小结：后台 UFS 检查在 14.0 成为可用能力，靠的是日志化软更新（一致性）＋快照（时间点）＋后台（并行）三者齐备；检查更彻底是动机，也是代价。",
]

P2 = [
    "14.5.2 讲日志化 UFS 的维护手法。14.0 说明里有一段直接把“此前不兼容”写了出来。",
    "引文 A：现在可以在运行日志化软更新的 UFS 文件系统上取快照，因而可以在运行中的文件系统上做后台转储，转储通过 dump(8) 的 -L 选项请求；此前 UFS 快照与日志化软更新不兼容。",
    "A 段的关键是括号里那句“此前不兼容”：14.0 不是新增了功能，而是解除了一条限制；理解这一点，才能理解维护手法的变化幅度。",
    "引文 B：libufs(3) 已更新以纳入这些检查，故所有文件系统工具都会执行；寻找备用超级块的代码已从 fsck_ffs(8) 移入共享文件，内核 loader 与所有文件系统工具均可使用。",
    "B 段讲的是实现层的整合：检查逻辑下沉到库，工具与 loader 共用；维护手法的可靠性因此不依赖某一个工具的版本。",
    "thesis 说“日志化软更新与快照配合，维护路径不再要求停机”——A 支持前半（配合），B 支持维护路径的工程基础（共享实现）。",
    "但“不再要求停机”要限定：它针对的是检查与转储两类操作；其他维护（如修复、扩容）仍可能需要独占。",
    "从工作流看，变化有三步：停机转储→在线快照转储→后台检查与转储并行；14.0 完成了第二步，也为第三步铺路。",
    "dump -L 选项的意义是把“后台”变成可请求的行为：管理员显式要求，系统按快照执行；默认仍是前台，选择权在运维。",
    "libufs 的下沉还有一层意义：备用超级块的定位从 fsck 工具移到共享文件后，loader 也能用；这意味着启动早期的恢复能力增强。",
    "对文件系统开发者，这代表检查与修复逻辑的复用面扩大；对用户，工具行为更一致，版本差异带来的差异变小。",
    "与 14.5.1 的分工：14.5.1 记检查（fsck），本节记备份（dump）；两者共用快照机制，但目的不同。",
    "与 14.5.3 的关系：停机窗口的压缩手段正是这两类后台能力的组合，14.5.3 记其计量。",
    "限度：说明未给快照的开销数据；在线转储对 I/O 的影响须实测，本节不推性能结论。",
    "小结：日志化 UFS 的维护手法＝快照（时间点）＋后台转储（dump -L）＋共享检查实现（libufs）；14.0 解除的是“快照与软更新不兼容”的限制，而非新增机制。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b057）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.5-文件系统维护逐渐脱离停机窗口"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.5\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write(BASE + r"\14.5.1-后台检查的可用性.md", "14.5.1", "后台检查的可用性",
      "14.0 允许在日志化软更新下后台执行 UFS 检查。",
      "2026-12-09 g6-b057 以 14.0 注记（ref 11502，L3）填充；条件齐备（一致性＋时间点＋并行）",
      P1, q1, q2, "14.0 说明记：日志化软更新下可用快照做后台文件系统检查。",
      "14.0 说明记：超级块 120 项／柱面组 20 项校验哈希，检查远超魔数。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(BASE + r"\14.5.2-日志化 UFS 的维护手法.md", "14.5.2", "日志化 UFS 的维护手法",
      "日志化软更新与快照配合，维护路径不再要求停机。",
      "2026-12-09 g6-b057 以 14.0 注记（ref 11502，L3）填充；解除的是“快照与软更新不兼容”的限制",
      P2, q3, q4, "14.0 说明记：软更新下可取快照、可后台转储（dump -L）；此前不兼容。",
      "14.0 说明记：libufs 纳入检查、备用超级块代码移入共享文件。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()