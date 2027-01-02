# sendmail 配置文档 cf/README（FreeBSD 源码树 contrib/sendmail） 引用卡

- **性质**：The FreeBSD Project 页面（`https://cgit.freebsd.org/src/plain/contrib/sendmail/cf/README`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b237；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/src/plain/contrib/sendmail/cf/README>
- **quote（逐字，3 处）**：
  1. Configuration files are contained in the subdirectory "cf", with a
suffix ".mc".  They must be run through "m4" to produce a ".cf" file.
You must pre-load "cf.m4":
  2. Sendmail uses the M4 macro processor to ``compile'' the configuration
files.  The most important thing to know is that M4 is stream-based,
that is, it doesn't understand about lines.
  3. This package requires a post-V7 version of m4; if you are running the
4.2bsd, SysV.2, or 7th Edition version.
- **考据注**：FreeBSD 源码树 contrib/sendmail/cf/README 的 cgit plain 原文（2027-01-02 curl 直取，193,148 字节）。查重：库内 cgit.freebsd.org 的 cf/README 零行（既有 sendmail 相关 ref 为 44doc SMM 与手册页，不同源），故新建。记：.mc 须经 m4 处理产生 .cf 并预载 cf.m4；M4 宏处理器“编译”配置文件、M4 为流式；该配置包要求 post-V7 m4；divert(-1)／divert(0) 等。引文保留原文换行与双空格。
- **考据日期**：2027-01-02（V60 补证批 b237；official_doc／L3）
