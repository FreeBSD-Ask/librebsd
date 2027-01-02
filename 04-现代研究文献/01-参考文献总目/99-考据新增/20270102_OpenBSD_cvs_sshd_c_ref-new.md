# OpenBSD CVS 日志：usr.bin/ssh/sshd.c 引用卡

- **性质**：The OpenBSD Project 页面（`https://cvsweb.openbsd.org/src/usr.bin/ssh/sshd.c`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://cvsweb.openbsd.org/src/usr.bin/ssh/sshd.c>
- **quote（逐字，3 处）**：
  1. revision 1.1/ (Download) - annotate - Sun, 26 Sep 1999 20:53:38 UTC by deraadt
i bet a lot of people didn't know what ssh 1.2.16 had a nice license.
well, except for the patent issues.  someone in sweden (forget their
name at the moment) cleaned out most of the patented code, and now
this code removes rsa code.  when this is done, it will link against
libssl, but the work isn't completely done yet.  then we need to bring
this up to modern days, featurewise.
  2. revision 1.40/ (Download) - annotate - Mon, 18 Oct 1999 06:16:50 UTC by markus
Tags: 2.6_BASE 
Changes since 1.39: +3 -4 (diff)
OpenSSH-1.2, read my lips: no more patches
  3. revision 1.231/ (Download) - annotate - Mon, 18 Mar 2002 17:50:31 UTC by provos
Changes since 1.230: +203 -6 (diff)
integrate privilege separated openssh; its turned off by default for now.
work done by me and markus@
- **考据注**：本件是 OpenBSD cvsweb 的 src/usr.bin/ssh/sshd.c 修订日志页正文抓取件；库内无同 URL 旧 ref。记：修订 1.1（1999-09-26 20:53:38 UTC，deraadt）、修订 1.40（1999-10-18 06:16:50 UTC，markus，带 2.6_BASE 标记）、修订 1.231（2002-03-18 17:50:31 UTC，provos，权限分离整合）三条记录。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
