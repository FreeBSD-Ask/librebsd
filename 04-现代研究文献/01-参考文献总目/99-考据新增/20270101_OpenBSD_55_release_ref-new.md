# OpenBSD 5.5（发行说明页） 引用卡

- **性质**：The OpenBSD Project 官方页面（`https://www.openbsd.org/55.html`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b203；source_url 四键查重见考据注）
- **source_url**：<https://www.openbsd.org/55.html>
- **quote（逐字，4 处）**：
  1. Releases and packages are now cryptographically signed with the signify(1) utility.
  2. The installer will verify all sets before installing. Installing without verification works, but is discouraged.
  3. Users are advised to verify the installer (bsd.rd, install55.iso, etc.) ahead of time using the signify(1) tool if available.
  4. pkg_add(1) now only trusts signed packages by default.
- **考据注**：本件是 OpenBSD 5.5 发行说明页（openbsd.org/55.html）正文抓取件；页面记 5.5 的发行信息、signify(1) 公钥清单、以及发行版与软件包改以 signify(1) 作密码学签名、安装器安装前验证全部集合、pkg_add(1) 默认只信任已签名软件包等。查重注：库内 ref2289 同 URL 但 fulltext 为邮件串（“衍生组采集2”占位件，内容非本页），本件另建。
- **考据日期**：2027-01-01（V60 补证批 b203；official_doc／L3）
