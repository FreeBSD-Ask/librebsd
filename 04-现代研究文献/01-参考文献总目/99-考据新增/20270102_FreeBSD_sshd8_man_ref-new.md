# sshd(8) — FreeBSD 15.2 手册页（OpenSSH daemon） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=sshd&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b258；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=sshd&sektion=8&format=ascii>
- **quote（逐字，3 处）**：
  1. chroot(2) directory used by sshd during privilege separation in the
pre-authentication phase.	The directory should not contain any
files and must be owned by root and not group or world-writable.
  2. Niels Provos and Markus Friedl contributed support for
privilege separation.
  3. sshd listens for connections from clients.  It is normally started at boot
from /etc/rc.d/sshd.  It forks a new daemon for each incoming connection.
The forked daemons handle key exchange, encryption, authentication, command
execution, and data exchange.
- **考据注**：本件为 FreeBSD 15.2 手册页 sshd(8) 的 ASCII 页面文本（man.freebsd.org，format=ascii）。查重：库内已有 sshd_config(5)（13102，man.openbsd.org）与 ssh(1)（13384），无 sshd(8) 条目，故新建。页面 FILES 段记 /var/empty 的用途、空与权限三条，AUTHORS 段记 Niels Provos 与 Markus Friedl 贡献降权分离支持，DESCRIPTION 段记每连接 fork 子进程。引文取页面 ASCII 抽取文本，逐行去掉行首缩进，行内空白（含制表符）原样保留。
- **考据日期**：2027-01-02（V60 补证批 b258；official_doc／L3）
