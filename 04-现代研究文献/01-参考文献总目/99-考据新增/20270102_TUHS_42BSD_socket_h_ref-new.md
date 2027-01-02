# 4.2BSD sys/h/socket.h (TUHS utree) 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/src/sys/h/socket.h`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/src/sys/h/socket.h>
- **quote（逐字，2 处）**：
  1. #define	AF_UNSPEC	0		/* unspecified */
#define	AF_UNIX		1		/* local to host (pipes, portals) */
#define	AF_INET		2		/* internetwork: UDP, TCP, etc. */
  2. /*
 * Protocol families, same as address families for now.
 */
#define	PF_UNSPEC	AF_UNSPEC
#define	PF_UNIX		AF_UNIX
#define	PF_INET		AF_INET
- **考据注**：本件是 TUHS utree 所载 4.2BSD 头文件 usr/src/sys/h/socket.h 源（文件头注 `socket.h 6.1 83/07/29`）；卡目录与树内 grep 该 URL 0 命中（新源）。源内以 #define 列 SOCK_ 型（1—5）、AF_ 地址族（0—12，AF_MAX 12）、PF_ 别名（与 AF_ 同值）、SO_ 选项与 SOMAXCONN 5。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
