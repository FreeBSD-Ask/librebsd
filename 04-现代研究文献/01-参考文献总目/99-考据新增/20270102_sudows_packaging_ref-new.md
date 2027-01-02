# Building Sudo Packages（sudo.ws 官方打包页） 引用卡

- **性质**：Sudo Project 页面（`https://www.sudo.ws/docs/packaging/`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b254；source_url 四键查重见考据注）
- **source_url**：<https://www.sudo.ws/docs/packaging/>
- **quote（逐字，2 处）**：
  1. On operating systems where sudo is available as a vendor-supplied package, mkpkg uses configure options that match the vendor sudo package as closely as possible.
  2. On such a system, sudo will be installed in the system location (usually /usr/bin/sudo ) instead of under the /usr/local hierarchy.
- **考据注**：sudo.ws 官方打包页（HTML；2027-01-02 curl 直取，92,308 字节；标签剥离、空白归一后读出）。查重：库内 source_url 无 sudo.ws/docs/packaging 行，新建。记：自 1.7.4 起 sudo 以二进制包形式发布；在 sudo 以厂商自带软件包形式提供的系统上，mkpkg 采用与厂商包尽量一致的 configure 选项，sudo 装到系统位置（通常 /usr/bin/sudo）而非 /usr/local 之下；PolyPkg 与 sudo.pp 生成包。
- **考据日期**：2027-01-02（V60 补证批 b254；official_doc／L3）
