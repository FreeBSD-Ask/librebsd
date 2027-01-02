# Postfix Overview - Goals and Features 引用卡

- **性质**：Wietse Venema 页面（`https://www.postfix.org/goals.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://www.postfix.org/goals.html>
- **quote（逐字，5 处）**：
  1. Wide dissemination. Postfix must be adopted by lots of people
in order to make a significant impact on Internet mail performance
and security. Therefore the software is given away for free, with
no strings attached to it.
  2. The goal of the Postfix project is to implement a viable alternative
to the UNIX Sendmail program.
  3. Compatibility. Postfix is designed to be sendmail-compatible
to make migration easy. Postfix supports /var[/spool]/mail,
/etc/aliases, NIS, and ~/.forward files.
However, Postfix also attempts to be easy to administer, and
therefore it does not use sendmail.cf.
  4. Flexibility. Postfix is built from over a dozen little programs
that each perform only one specific task: receive a message via
SMTP, deliver a message via SMTP, deliver a message locally, rewrite
an address, and so on. Sites with specific requirements can replace
one or more little programs by alternative versions.
  5. Security. Postfix uses multiple layers of defense to protect
the local system against intruders. Almost every Postfix daemon
can run in a chroot jail with fixed low privileges. There
is no direct path from the network to the security-sensitive local
delivery programs - an intruder has to break through several other
programs first. Postfix does not even trust the contents of its
own queue files, or the contents of its own IPC messages. Postfix
filters sender-provided information before exporting it via
environment variables. Last but not least, no Postfix program is
set-uid.
- **考据注**：本件是 Postfix 旧版 Overview 的 Goals and Features 页（goals.html；页面注不再维护，为旧链接保留）。查重：库内 postfix.org 的 source_url 零条，故新建。HTML 经 b211 抽取器转文本，引文按抽取文本逐字。页面记：项目总目标是实现 UNIX Sendmail 的可行替代；具体目标列广泛传播、性能、兼容、安全与稳健、灵活性、安全等条；兼容条称支持 /var[/spool]/mail、/etc/aliases、NIS 与 ~/.forward 而不使用 sendmail.cf；灵活性条称由十几个小程序构成、可替换其中若干；安全条称多层防线且无 set-uid 程序。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
