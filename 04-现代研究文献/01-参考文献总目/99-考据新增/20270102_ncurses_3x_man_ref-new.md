# ncurses(3x) — character-cell video terminal interface with optimized output 引用卡

- **性质**：Dickey T E; Ben-Halim Z M; Raymond E S 页面（`https://invisible-island.net/ncurses/man/ncurses.3x.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b226；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/man/ncurses.3x.html>
- **quote（逐字，3 处）**：
  1. The "new curses" library offers the programmer a terminal-independent
 means of reading keyboard and mouse input and writing to character-cell
 displays that support an addressable cursor. The library optimizes its
 output to minimize screen updates. ncurses replaces the curses
 libraries from System V Release 4 Unix ("SVr4") and 4.4BSD Unix, the
 development of which ceased in the 1990s.
  2. ncurses permits control of the terminal screen's contents; abstraction
 and subdivision thereof with windows and pads; acquisition of keyboard
 and mouse events; selection of color and rendering attributes (such as
 bold or underline); the definition and use of soft label keys; access
 to the terminfo terminal capability database; a termcap compatibility
 interface; and an abstraction of the system's API for manipulating the
 terminal (such as termios(3)).
  3. ncurses implements the interface described by X/Open Curses Issue 7.
 In many behavioral details not standardized by X/Open, ncurses emulates
 the curses library of SVr4 and provides numerous useful extensions.
- **考据注**：本件为 ncurses(3x) 手册页（页面署 ncurses 6.6，patch 20261219）。查重：库内无本 URL；ref10857／10858 为公告与 FAQ，b216 所建 terminfo(5) 卡为另一页，均不同源，故新建。页面记库的定位（terminal-independent）、抽象清单（窗口、terminfo、termcap 接口、termios 抽象）与 X/Open Curses Issue 7 的符合声明。
- **考据日期**：2027-01-02（V60 补证批 b226；official_doc／L3）
