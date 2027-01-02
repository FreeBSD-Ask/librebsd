# tic(1) — FreeBSD 手册页（terminfo 与 termcap 描述编译） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=tic&sektion=1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b224；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=tic&sektion=1>
- **quote（逐字，1 处）**：
  1. tic translates a terminfo file from source format into the compiled format used by the ncurses(3X) library. As described in term(5), the database may be either a directory tree (one file per terminal entry) or a hashed database (one record per entry). The tic command writes only one type of entry, depending on how it was built
- **考据注**：FreeBSD man.cgi 的 tic(1) 渲染页（2027-01-01 curl 直取，pre 段抽取）。查重：库内 query=tic&sektion=1 零行，故新建。引文为 HTML 抽取后连续空白并作单空格，逐字未改。记 tic 把 terminfo 源格式译为编译格式、数据库可为目录树或散列数据库。
- **考据日期**：2027-01-01（V60 补证批 b224；official_doc／L3）
