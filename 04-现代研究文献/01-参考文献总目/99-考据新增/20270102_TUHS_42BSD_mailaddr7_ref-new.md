# 4.2BSD mailaddr(7)（邮件寻址说明，TUHS 收录） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/src/usr.lib/sendmail/doc/mailaddr.7`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b235；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/src/usr.lib/sendmail/doc/mailaddr.7>
- **quote（逐字，3 处）**：
  1. Compatibility. Certain old address formats are converted to the new format to provide compatibility with the previous mail system. In particular, host:user is converted to user@host to be consistent with the rcp (1C) command.
  2. The current implementation is not able to route messages automatically through the UUCP network. Until that time you must explicitly tell the mail system which hosts to send your message through to get to your final destination.
  3. Differences with ARPA Protocols. Although the UNIX addressing scheme is based on the ARPA mail addressing protocols, there are some significant differences. At the time of this writing the only “top level” domain defined by ARPA is the “.ARPA” domain itself. This is further restricted to having only one level of host specifier. That is, the only addresses that ARPA accepts at this time must be in the format “user@host.ARPA” (where “host” is one word). In particular, addresses such as: eric@monet.Berkeley.ARPA are not currently legal under the ARPA protocols. For this reason, these addresses are converted to a different format on output to the ARPANET, typically: eric%monet@Berkeley.ARPA
- **考据注**：本件是 TUHS utree 所载 4.2BSD 源树 usr/src/usr.lib/sendmail/doc/mailaddr.7（文件头注 mailaddr.7 4.1 7/28/83）；reference 表按 source_url LIKE '%mailaddr%' 查 0 命中（新源）。页面为 roff 源，引文按宏渲染读出（同 ref10841 先例），不以源码字面充逐字。页面记 user@domain 格式、旧式 host:user 与 host!user 的转换、UUCP 网须显式告知路径、route-addrs 语法与 ARPA 顶层域只有 .ARPA 的限制。
- **考据日期**：2027-01-02（V60 补证批 b235；official_doc／L3）
