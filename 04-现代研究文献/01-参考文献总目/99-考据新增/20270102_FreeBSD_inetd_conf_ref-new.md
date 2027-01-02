# inetd.conf（FreeBSD 源码树 usr.sbin/inetd/inetd.conf 默认配置文本） 引用卡

- **性质**：The FreeBSD Project 页面（`https://cgit.freebsd.org/src/plain/usr.sbin/inetd/inetd.conf`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b251；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/src/plain/usr.sbin/inetd/inetd.conf>
- **quote（逐字，2 处）**：
  1. # Internet server configuration database
#
# Define *both* IPv4 and IPv6 entries for dual-stack support.
# To disable a service, comment it out by prefixing the line with '#'.
# To enable a service, remove the '#' at the beginning of the line.
  2. #ssh	stream	tcp	nowait	root	/usr/sbin/sshd		sshd -i
#ssh	stream	tcp6	nowait	root	/usr/sbin/sshd		sshd -i
#telnet	stream	tcp	nowait	root	/usr/local/libexec/telnetd	telnetd
#telnet	stream	tcp6	nowait	root	/usr/local/libexec/telnetd	telnetd
- **考据注**：本件是 FreeBSD 源码树 usr.sbin/inetd/inetd.conf 的 cgit plain 纯文本（6,322 字节，main 分支，2027-01-02 curl 直取）。查重：库内 source_url 含 inetd.conf 者零条，V60 树内无此 URL，故新建。文件记：首注 Internet server configuration database；双栈须 IPv4 与 IPv6 各立一行；停用即在行首加 #、启用即去掉 #；默认全部注释（ftp、ssh、telnet、shell、login、finger、comsat、ntalk、tftp、bootps 等行）；ssh 行以 stream/tcp/nowait/root 调 /usr/sbin/sshd sshd -i，telnet 行调 /usr/local/libexec/telnetd，ftp 行调 /usr/local/libexec/ftpd，finger 行为 nowait/3/10 nobody。
- **考据日期**：2027-01-02（V60 补证批 b251；official_doc／L3）
