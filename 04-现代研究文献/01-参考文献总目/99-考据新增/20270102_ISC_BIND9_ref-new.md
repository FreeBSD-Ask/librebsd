# BIND 9 引用卡

- **性质**：Internet Systems Consortium (ISC) 页面（`https://www.isc.org/bind/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b246；source_url 四键查重见考据注）
- **source_url**：<https://www.isc.org/bind/>
- **quote（逐字，3 处）**：
  1. BIND 9 has evolved to be a very flexible, full-featured DNS system. Whatever your application is, BIND 9 probably has the required features. As the first, oldest, and most commonly deployed solution, there are more network engineers who are already familiar with BIND 9 than with any other system.
  2. Most operating systems also offer BIND 9 packages for their users. These may be built with a different set of defaults than the standard BIND 9 distribution, and some of them add a version number of their own that does not map exactly to the ISC BIND 9 version.
  3. BIND 9 is transparent open source, licensed under the MPL 2.0 license. Users are free to add functionality to BIND 9 and contribute back to the community through our open GitLab.
- **考据注**：查重：references_fulltext 库 source_url 含 isc.org 者两条（2512 bindhistory、11654 licenses），无 /bind/ 页；V60 树内 grep 该 URL 0 命中（新源；apply 时按 sha256／source_url 二次查重）。页面“Why use BIND 9?”节记 BIND 9 为首先、最久、部署最广的方案，熟悉 BIND 9 的网络工程师多于任何其他系统；同页记多数操作系统提供 BIND 9 发行包，且默认值可能与 ISC 官方版不同；另记 BIND 9 以 MPL 2.0 许可发布。
- **考据日期**：2027-01-02（V60 补证批 b246；official_doc／L3）
