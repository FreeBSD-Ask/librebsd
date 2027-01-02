# ncurses(3x) — ncurses 手册页（字符单元终端界面） 引用卡

- **性质**：Thomas E. Dickey 页面（`https://invisible-island.net/ncurses/man/ncurses.3x.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b225；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/man/ncurses.3x.html>
- **quote（逐字，4 处）**：
  1. ncurses permits control of the terminal screen's contents; abstraction and subdivision thereof with windows and pads; acquisition of keyboard and mouse events; selection of color and rendering attributes (such as bold or underline); the definition and use of soft label keys; access to the terminfo terminal capability database; a termcap compatibility interface; and an abstraction of the system's API for manipulating the terminal (such as termios(3)).
  2. the management of such information is the province of the terminfo(3x) API, a feature of every standard curses implementation.
  3. ncurses implements the interface described by X/Open Curses Issue 7. In many behavioral details not standardized by X/Open, ncurses emulates the curses library of SVr4 and provides numerous useful extensions.
  4. The "new curses" library offers the programmer a terminal-independent means of reading keyboard and mouse input and writing to character-cell displays that support an addressable cursor. The library optimizes its output to minimize screen updates. ncurses replaces the curses libraries from System V Release 4 Unix ("SVr4") and 4.4BSD Unix, the development of which ceased in the 1990s.
- **考据注**：本件为 ncurses 项目 ncurses(3x) 手册页（invisible-island.net，页面署 ncurses 6.6 patch 20261219，2026-12-12）。查重：库内无 invisible-island.net 的 ncurses(3x) 条目，故新建。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b225；official_doc／L3）
