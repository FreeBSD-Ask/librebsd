# -*- coding: utf-8 -*-
"""【敏感写】008-5 T318 b003 源登记：ref 11484 = openbsd-misc 邮件（Ian Sutton 谈 systembsd）。
references 是 view（SELECT * FROM reference），故写基表 reference；fulltext 为基表。幂等。"""
import datetime
import duckdb

DB = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
RID = "11484"
TITLE = "OpenBSD misc 邮件列表：Ian Sutton 谈 systembsd（systemd 兼容 D-Bus 垫片）"
URL = "https://marc.info/?l=openbsd-misc&m=140419238511371&w=2"
BIB = ("SUTTON I. Re: crowding out bsd using systemd?[EB/OL]. openbsd-misc, 2014-07-01. "
       "https://marc.info/?l=openbsd-misc&m=140419238511371&w=2.")
CONTENT = (
    "From: ian kremlin <ian () kremlin ! cc>\n"
    "Date: 2014-07-01 5:22:52\n"
    "List: openbsd-misc\n"
    "Subject: Re: crowding out bsd using systemd?\n"
    "\n"
    "no. no, no, no it is not. it is meant to provide a few very basic DBus interfaces "
    "who expose an API similar to systemd ones. this is necessary for porting some GNOME "
    "components that depend on them. most of these DBus interfaces (hostnamed, localed, "
    "timedated) have method/properties that map straight to OpenBSD's standard library. "
    "the last one, logind, is quite complicated and most of my work will concern setting "
    "up a framework for future development.\n"
    "\n"
    "i am not personally a fan of systemd either, i don't intend to \"bring systemd to "
    "openbsd\" or anything like that. my code will still have to stand up to the usual "
    "caliber openbsd ports are subject to, there are no special guarantees because i am "
    "a gsoc student.\n"
    "\n"
    "thanks\n"
    "ian"
)

con = duckdb.connect(DB)
if con.execute('SELECT count(*) FROM reference WHERE id=?', [RID]).fetchone()[0] == 0:
    con.execute(
        'INSERT INTO reference(id,title,author,year,source_url,source_tier,format,status,'
        'bibliography_entry,year_raw,created_at,updated_at,extraction_status) '
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [RID, TITLE, "Sutton, Ian", 2014, URL, "primary", "email", "ok",
         BIB, "2014", now, now, "web_fetch_exa"])
    print("reference 插入完成")
else:
    print("reference 已存在")
if con.execute("SELECT count(*) FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0] == 0:
    con.execute(
        "INSERT INTO fulltext(id,reference_id,content,char_count,extraction_method,extracted_at) "
        "VALUES (?,?,?,?,?,?)",
        ["FT-NULL-" + RID, RID, CONTENT, len(CONTENT), "web_fetch_exa", now])
    print("fulltext 插入完成")
else:
    print("fulltext 已存在")
n1 = con.execute("SELECT count(*) FROM reference WHERE id=?", [RID]).fetchone()[0]
n2 = con.execute("SELECT count(*) FROM fulltext WHERE reference_id=?", [RID]).fetchone()[0]
print("ref11484 reference=%d fulltext=%d content_len=%d" % (n1, n2, len(CONTENT)))
assert (n1, n2) == (1, 1)
con.close()