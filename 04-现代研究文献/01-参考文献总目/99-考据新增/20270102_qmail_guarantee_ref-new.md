# The qmail security guarantee 引用卡

- **性质**：D. J. Bernstein 页面（`https://cr.yp.to/qmail/guarantee.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://cr.yp.to/qmail/guarantee.html>
- **quote（逐字，6 处）**：
  1. Every few months CERT announces Yet Another Security Hole In
Sendmail---something that lets local or even remote users take complete
control of the machine. I'm sure there are many more holes waiting to be
discovered; sendmail's design means that any minor bug in 41000 lines of
code is a major security risk.
  2. As it turned out,
fourteen security holes
were discovered in sendmail in 1996 and 1997.
  3. Of the twenty most recent sendmail security holes,
eleven worked only because the entire sendmail system is setuid.
Only one qmail program is setuid: qmail-queue.
Its only purpose is to add a new mail message to the outgoing queue.
  4. Do as little as possible as root.
The entire sendmail system runs as root,
so there's no way that its mistakes
can be caught by the operating system's built-in protections.
In contrast,
only two qmail programs, qmail-start and qmail-lspawn, run as root.
  5. Move separate functions into mutually untrusting programs.
Even if qmail-smtpd, qmail-send, qmail-rspawn, and qmail-remote
are completely compromised,
so that an intruder has control over the
qmaild, qmails, and qmailr accounts and the mail queue,
he still can't take over your system.
None of the other programs trust the results from these four.
In fact, these programs don't even trust each other.
  6. The reason I started the qmail project was that
I was sick of the security holes in sendmail and other MTAs.
- **考据注**：本件是 qmail 安全保证页（cr.yp.to/qmail/guarantee.html，HTML）。查重：库内无此 URL，故新建。HTML 经 b211 抽取器转文本，引文按抽取文本逐字。页面记：1997 年 3 月悬赏 500 美元征集 qmail 安全漏洞；引 1995 年 12 月文字称 CERT 每隔数月发布 sendmail 漏洞；记 1996 与 1997 两年发现十四个 sendmail 安全漏洞；七条设计规则（程序与文件非地址、setuid 程序尽量少做、root 程序尽量少做、功能移入互不信任程序、不解析、保持简单、写无错代码）。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
