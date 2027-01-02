# curs_termcap(3x) — ncurses 手册页（termcap 兼容层） 引用卡

- **性质**：Thomas E. Dickey 页面（`https://invisible-island.net/ncurses/man/curs_termcap.3x.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b225；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/man/curs_termcap.3x.html>
- **quote（逐字，4 处）**：
  1. ncurses provides the foregoing variables and functions as a compatibility layer for programs that use the termcap library. The API is the same, but behavior is emulated using the terminfo database. Thus, it can be used only to query the capabilities of terminal database entries for which a terminfo entry has been compiled.
  2. tgetent loads the terminal database entry for name; see term(7). This must be done before calling any of the other functions.
  3. ncurses ignores the buffer pointer bp, as do other termcap implementations conforming to portions of X/Open Curses now withdrawn. The BSD termcap library would store a copy of the terminal type description in the buffer referenced by this pointer. terminfo stores terminal type descriptions in compiled form, which is not the same thing.
  4. The meanings of the return values differ. The BSD termcap library does not check whether the terminal type description includes the generic (gn) capability, nor whether the terminal type description supports an addressable cursor, a property essential for any curses implementation to operate.
- **考据注**：本件为 ncurses 项目 curs_termcap(3x) 手册页（invisible-island.net，页面署 ncurses 6.6，2026-08-22）。查重：库内无 invisible-island.net 的 curs_termcap(3x) 条目（ref13245 为 man.freebsd.org 同页渲染之另一源，URL 不同），故新建。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b225；official_doc／L3）
