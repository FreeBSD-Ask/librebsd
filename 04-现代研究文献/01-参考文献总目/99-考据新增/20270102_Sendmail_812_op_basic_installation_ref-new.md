# Sendmail Installation and Operation Guide (8.12) — BASIC INSTALLATION 引用卡

- **性质**：Eric Allman 页面（`https://sendmail.org/~ca/email/doc8.12/op-sh-1.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b237；source_url 四键查重见考据注）
- **source_url**：<https://sendmail.org/~ca/email/doc8.12/op-sh-1.html>
- **quote（逐字，4 处）**：
  1. The distribution includes an m4-based configuration package that hides a lot of the complexity. See cf/README for details. Our configuration files are processed by m4 to facilitate local customization; the directory cf of the sendmail distribution directory contains the source files.
  2. If sendmail is invoked as mailq, it will simulate the -bp flag (i.e., sendmail will print the contents of the mail queue; see below). This should be a link to /usr/sbin/sendmail.
  3. It will be necessary to start up the sendmail daemon when your system reboots. This daemon performs two functions: it listens on the SMTP socket for connections (to receive mail from a remote system) and it processes the queue periodically to insure that mail gets delivered when hosts come up.
  4. The directory /var/spool/mqueue should be created to hold the mail queue. This directory should be mode 700 and owned by root.
- **考据注**：sendmail.org 所载 8.12 版《Sendmail 安装与操作指南》BASIC INSTALLATION 章（op-sh-1.html）。查重：库内 op-sh-1.html 零行，故新建。HTML 抽取后连续空白与换行并作单空格，字词未改（同 b224 r1 先例）。记 §1.2：发行版含 m4-based 配置包；配置文件由 m4 处理以利本地定制；§1.3.9 /etc/rc 启动守护；§1.3.12 mailq 链接模拟 -bp；§1.3.6 /var/spool/mqueue 目录。
- **考据日期**：2027-01-02（V60 补证批 b237；official_doc／L3）
