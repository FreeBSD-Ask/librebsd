# curs_initscr(3x) — ncurses 手册页（初始化、操作与拆除 curses 终端接口） 引用卡

- **性质**：Thomas E. Dickey 页面（`https://invisible-island.net/ncurses/man/curs_initscr.3x.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b223；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/man/curs_initscr.3x.html>
- **quote（逐字，1 处）**：
  1. The program must also call endwin for each terminal being used before exiting from curses. If newterm is called more than once for the same terminal, the first terminal referred to must be the last one for which endwin is called. A program should always call endwin before exiting the application or temporarily suspending curses's management of the terminal.
- **考据注**：本件为 ncurses 手册页 curs_initscr(3x)（页面署 2026-12-19，ncurses 6.6）。查重：库内无本页 URL，故新建。记 endwin 须在退出或暂挂前调用，及复位颜色、移光标、停光标寻址模式（rmcup）、恢复终端模式诸项。引文为 HTML 抽取后连续空白并作单空格，逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b223；official_doc／L3）
