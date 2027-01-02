# qmail: the Internet's MTA of choice 引用卡

- **性质**：D. J. Bernstein 页面（`https://cr.yp.to/qmail.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://cr.yp.to/qmail.html>
- **quote（逐字，4 处）**：
  1. qmail is a secure, reliable, efficient, simple message transfer agent.
It is designed for typical Internet-connected UNIX hosts.
  2. Secure: Security isn't just a goal, but an absolute requirement. Mail
delivery is critical for users; it cannot be turned off, so it must be
completely secure. (This is why I started writing qmail: I was sick of
the security holes in sendmail and other MTAs.)
  3. As of October 2001,
qmail is the second most common SMTP server on the Internet,
and has by far the
fastest growth
of any SMTP server.
  4. clear separation between addresses, files, and programs
minimization of setuid code (qmail-queue)
minimization of root code (qmail-start, qmail-lspawn)
five-way trust partitioning---security in depth
- **考据注**：本件是 qmail 官方主页（cr.yp.to/qmail.html，HTML）。查重：库内 cr.yp.to 零条，V60 树内无此 URL，故新建。HTML 经 b211 抽取器转文本，引文按抽取文本逐字。页面记：qmail 是安全、可靠、高效、简单的 MTA，面向典型联网 UNIX 主机；至 2001 年 10 月为互联网第二常见 SMTP 服务器、增速最快；Secure 条称安全是绝对要求、写 qmail 起因是 sendmail 等 MTA 的安全漏洞；功能清单 Security 项列地址／文件／程序分离、setuid 代码最小化、root 代码最小化与五方信任划分。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
