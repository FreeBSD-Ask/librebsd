# -*- coding: utf-8 -*-
"""008-3 V64 b038 S3：OpenBSD anoncvs／mail／hackathons 十节（ch5）。"""
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
CVS = "SRC-ref:10805"
MAIL = "SRC-ref:10809"
HAK = "SRC-ref:10064"
A_CVS = "url:https://www.openbsd.org/anoncvs.html"
A_MAIL = "url:https://www.openbsd.org/mail.html"
A_HAK = "url:https://www.openbsd.org/hackathons.html"

Q_521 = "The OpenBSD Project currently has four active source repositories:"
Q_522 = ("There are two levels of source tree access: Read-write access for developers Read-only "
         "access for everyone")
Q_523 = ("Anonymous CVS works directly against a central source code repository. This means that "
         "you have the full set of CVS commands available to control merging and updating your "
         "changes with other source changes, performing diffs, change histories and other "
         "queries against the central repository.")
Q_535 = ("While you can download the entire source tree from an AnonCVS server, you can save time "
         "and bandwidth by pre-loading your tree with the source tarballs.")
Q_572 = ("Plain text, 72 characters per line. Many subscribers and developers read their mail on "
         "text-based mailers like mail(1), emacs or mutt, and they often find HTML-formatted "
         "messages (or lines that stretch beyond 72 characters) unreadable.")
Q_573 = ("Include a useful Subject line. Messages with an empty Subject will get bounced to the "
         "list manager and will take longer to show up.")
Q_574 = ("Do your homework before you post. If you have an installation question, make sure that "
         "you have read the relevant documents, such as the INSTALL.* text files in the "
         "installation directories, the FAQ and the relevant man pages (start with afterboot(8)). "
         "Also check the mailing list archives.")
Q_575 = ("A small number of attachment types are allowed on the mailing lists to support sending "
         "patches, shar(1) files, images and small tar or zip files. Other attachment types may "
         "cause messages to be sent to the moderator for approval.")
Q_581 = ("In June of 1999, OpenBSD held the first hackathon. A bunch of developers from around the "
         "world congregated into a house in Calgary")
Q_584 = ("Hackathon attendees come by invitation only. Some new people in the community who show "
         "promise are sometimes invited to see if they have what it takes.")

JOBS = [
    ("V64.5.2.1", CVS, A_CVS, Q_521, "2026", "year",
     "项目现设四个在役源码仓库：src、ports、www、xenocara。",
     "四仓库划分的成文：官方 AnonCVS 页列 src、ports、www、xenocara 四个在役源码仓库——仓库分治是公开写定的结构。"),
    ("V64.5.2.2", CVS, A_CVS, Q_522, "2026", "year",
     "源码树权限分读写两级：开发者可写，所有人可读。",
     "读写两级的权限划分：官方页写明源码树访问只有两级，开发者读写、其他人只读——权限阶梯仅两档。"),
    ("V64.5.2.3", CVS, A_CVS, Q_523, "2026", "year",
     "匿名 CVS 直连中央仓库，合并失败时保留本地副本并给出带注解的改动。",
     "中央仓库的合并机制：匿名 CVS 直连中央仓库，全套 CVS 命令可用，合并不成时保留未改动副本并给注解改动——中央仓库是唯一汇合点。"),
    ("V64.5.3.5", CVS, A_CVS, Q_535, "2026", "year",
     "整棵源码树可直接从匿名 CVS 服务器下载，亦可用源码 tarball 预载以省时省带宽。",
     "读取权限的公众面向：整棵源码树可从匿名服务器下载，另备 tarball 预载以省带宽——读取面对公众无门槛。"),
    ("V64.5.7.2", MAIL, A_MAIL, Q_572, "2026", "year",
     "列表邮件须纯文本、每行七十二字符，因许多读者用文本邮件程序，超宽行不可读。",
     "纯文本与七十二列宽：邮件须纯文本、每行七十二字符，因许多读者用文本邮件程序，超宽行不可读——体例约束落在阅读端。"),
    ("V64.5.7.3", MAIL, A_MAIL, Q_573, "2026", "year",
     "主题行须有意义：空主题会被退回列表管理并延迟送达。",
     "主题行的基本规定：主题行须有意义，空主题退回列表管理并延迟送达——主题行被当作可操作的准入条件。"),
    ("V64.5.7.4", MAIL, A_MAIL, Q_574, "2026", "year",
     "发问前须先读相关文档、FAQ 与人页并查列表存档。",
     "提问前的自查准则：发问前须先读 INSTALL.*、FAQ、人页并查列表存档——自查被写成发问的前置义务。"),
    ("V64.5.7.5", MAIL, A_MAIL, Q_575, "2026", "year",
     "只允许少量附件类型（补丁、shar、图像、小 tar／zip），其余须经审核。",
     "附件类型的白名单：只允许补丁、shar、图像与小 tar／zip 等少量类型，其余送审核——附件按白名单准入。"),
    ("V64.5.8.1", HAK, A_HAK, Q_581, "1999", "year",
     "首次黑客松于 1999 年 6 月在卡尔加里的一所住宅举行。",
     "首次黑客松的地点：1999 年 6 月首次黑客松在卡尔加里一所住宅举行——事件的时间与地点由官方页写定。"),
    ("V64.5.8.4", HAK, A_HAK, Q_584, "2026", "year",
     "黑客松仅限受邀者参加，社区中显露潜力的新人有时受邀以试其能力。",
     "黑客松邀请制的准入：仅限受邀者参加，社区中显露潜力的新人有时受邀以试其能力——准入由邀请而非报名决定。"),
]


def main(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            base = 500291
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500291 AND 500300"
            ).fetchone()[0]
            assert taken == 0, f"water range occupied: {taken}"
            out = []
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b038", NOW],
                )
                con.execute(
                    "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                    " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                )
                out.append((sub, cid, ev))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for x in out:
        print("\t".join(x))
    return 0


if __name__ == "__main__":
    sys.exit(main("--apply" in sys.argv))