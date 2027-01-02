# curs_termcap(3X) — FreeBSD 手册页（termcap 兼容层） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=termcap&sektion=3`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b216；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=termcap&sektion=3>
- **quote（逐字，2 处）**：
  1. tgetent loads the terminal database entry for name; see term(7). This must be done before calling any of the other functions.
  2. ncurses provides the foregoing variables and functions as a compatibility layer for programs that use the termcap library. The API is the same, but behavior is emulated using the terminfo database. Thus, it can be used only to query the capabilities of terminal database entries for which a terminfo entry has been compiled.
- **考据注**：本件为 FreeBSD man.cgi 的 termcap(3) 请求所渲染的 curs_termcap(3X) 页面（ncurses 的 termcap 兼容层手册页，署 FreeBSD 15.2）。查重：库内无 man.freebsd.org 的 termcap(3) 条目；既有 ref10769 为 4.4BSD termcap(3)（TUHS 收录），不同源，故新建。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-01（V60 补证批 b216；official_doc／L3）
