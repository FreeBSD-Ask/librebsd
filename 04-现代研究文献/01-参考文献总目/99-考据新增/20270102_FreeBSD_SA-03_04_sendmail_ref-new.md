# FreeBSD-SA-03:04 sendmail header parsing buffer overflow 引用卡

- **性质**：FreeBSD Security Team 页面（`https://www.freebsd.org/security/advisories/FreeBSD-SA-03:04.sendmail.asc`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b239；source_url 四键查重见考据注）
- **source_url**：<https://www.freebsd.org/security/advisories/FreeBSD-SA-03:04.sendmail.asc>
- **quote（逐字，1 处）**：
  1. ISS has identified a buffer overflow that may occur during header
parsing in all versions of sendmail after version 5.79.

In addition, Sendmail, Inc. has identified and corrected a defect in
buffer handling within sendmail's RFC 1413 ident protocol support.

III. Impact

A remote attacker could create a specially crafted message that may
cause sendmail to execute arbitrary code with the privileges of the
user running sendmail, typically root.  The malicious message might be
handled (and therefore the vulnerability triggered) by the initial
sendmail MTA, any relaying sendmail MTA, or by the delivering sendmail
process.
- **考据注**：FreeBSD 安全公告 FreeBSD-SA-03:04（2003-03-03 发布，Credits: Mark Dowd (ISS)），PGP 签名纯文本（.asc）。查重：库内 source_url 含 FreeBSD-SA-03:04 0 条，V60 树 0 命中（新源）。记信头解析缓冲区溢出（5.79 之后各版）与 ident 协议支持中的缓冲处理缺陷；影响节称特制邮件可令 sendmail 以运行用户（通常 root）权限执行任意代码。
- **考据日期**：2027-01-02（V60 补证批 b239；official_doc／L3）
