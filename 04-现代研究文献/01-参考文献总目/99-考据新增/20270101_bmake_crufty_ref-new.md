# bmake（bmake 项目主页） 引用卡

- **性质**：Simon J. Gerraty 页面（`https://www.crufty.net/help/sjg/bmake.html`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b205；source_url 四键查重见考据注）
- **source_url**：<https://www.crufty.net/help/sjg/bmake.html>
- **quote（逐字，9 处）**：
  1. I did an autoconf version of NetBSD's make that I'll refer to as bmake(1) from here on.
  2. As noted above; bmake is derived from NetBSD's make(1), its goal is to be a portable version of same, so new features are added via imports of NetBSD's make (I'm a NetBSD committer). Thus bmake is kept in sync with NetBSD's make.
  3. Since about 2003, the bmake version typically represents the date of import from NetBSD, and I avoid any code changes in bmake which are not strictly related to portability. All new features come via NetBSD make.
  4. Each new version of bmake goes through the above on several platforms (NetBSD, FreeBSD, SunOS, Linux, OS/X), and I typically spend a week building Junos with it before posting.
  5. Folk who just run boot-strap as above probably won't notice, but as of bmake-20100222 , there is no longer a need for a native make program during the bootstraping of bmake.
  6. The latest bmake is available from the following urls: https://www.crufty.net/ftp/pub/sjg/bmake.tar.gz https://ftp.netbsd.org:/pub/NetBSD/misc/sjg/bmake.tar.gz
  7. Since 2010-09 bmake supports meta mode - contributed by Juniper Networks.
  8. Since bmake-20121212 the distribution includes the mk/* files from my mk.tar.gz .
  9. FreeBSD 10.0 and later also use bmake (I'm a FreeBSD committer as well).
- **考据注**：本件是 bmake 项目主页（crufty.net/help/sjg/bmake.html）正文抓取件；页面记 bmake 为 NetBSD make(1) 的 autoconf 可移植版（作者自述）、与 NetBSD make 的同步机制、mk/* 文件、boot-strap 与 meta mode 等。
- **考据日期**：2027-01-01（V60 补证批 b205；official_doc／L3）
