# 4.3BSD usr/src/lib/libc/net/Makefile（TUHS 收录的 4.3BSD 源码树，@(#)Makefile 5.13 (Berkeley) 3/18/86） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/src/lib/libc/net/Makefile`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b243；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/src/lib/libc/net/Makefile>
- **quote（逐字，1 处）**：
  1. SRCS=	getnetbyaddr.c getnetent.c getnetbyname.c \
	getproto.c getprotoent.c getprotoname.c \
	getservent.c getservbyport.c getservbyname.c \
	rcmd.c rexec.c ruserpass.c \
	res_comp.c res_debug.c res_init.c res_mkquery.c res_send.c
- **考据注**：本件是 TUHS utree 收录的 4.3BSD 源码树中 libc/net 的 Makefile（页面 pre 块为原文件，实体解码后照录）。查重：库内 source_url 含 utree.pl 且属 4.3BSD libc/net 者 0 条（新源）。文件抬头 @(#)Makefile 5.13 (Berkeley) 3/18/86；SRCS 列 getnetbyaddr、getnetent、getnetbyname、getproto*、getserv*、rcmd、rexec、ruserpass 与 res_comp、res_debug、res_init、res_mkquery、res_send，构建 netlib。
- **考据日期**：2027-01-02（V60 补证批 b243；official_doc／L3）
