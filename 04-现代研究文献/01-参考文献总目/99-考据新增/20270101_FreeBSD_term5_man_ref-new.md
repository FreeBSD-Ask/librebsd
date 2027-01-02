# term(5) — FreeBSD 手册页（编译后的 terminfo 终端描述） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=term&sektion=5`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b224；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=term&sektion=5>
- **quote（逐字，2 处）**：
  1. tic(1) compiles a terminfo terminal type description, and setupterm(3X) reads it. A compiled description may be stored in a file or in a database of, potentially, many such descriptions. Further, a compiled description may be in one of two formats: one similar to that used by System V, and a newer, extensible format employed exclusively by ncurses
  2. The magic number in a binary terminfo file is the first 16 bits (two bytes). Besides making it more reliable for the library to check that a file is terminfo, utilities such as file(1) also use that to tell what the file-format is. System V defined more than one magic number, with 0433, 0435 as screen-dumps (see scr_dump(5)). This implementation uses 01036 as a continuation of that sequence, but with a different high-order byte to avoid confusion
- **考据注**：FreeBSD man.cgi 的 term(5) 渲染页（页面署 2025-08-16 版；2027-01-01 curl 直取，pre 段抽取）。查重：库内 query=term&sektion=5 零行，故新建。引文为 HTML 抽取后连续空白并作单空格，逐字未改。记 tic(1) 编译、setupterm(3X) 读取、两种编译格式与魔数 01036。
- **考据日期**：2027-01-01（V60 补证批 b224；official_doc／L3）
