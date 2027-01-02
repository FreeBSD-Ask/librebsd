# terminfo(5) — ncurses 手册页（终端能力数据库） 引用卡

- **性质**：Thomas E. Dickey; Zeyd M. Ben-Halim; Eric S. Raymond 页面（`https://invisible-island.net/ncurses/man/terminfo.5.html`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b216；source_url 四键查重见考据注）
- **source_url**：<https://invisible-island.net/ncurses/man/terminfo.5.html>
- **quote（逐字，6 处）**：
  1. The database describes devices by cataloging capabilities they possess. For example, ANSI X3.64, ECMA-48, and ISO 6429 standardize the escape sequences that configure and direct the operation of character-cell video terminals in numerous respects. It furthermore offers initialization and reset parameters as well as padding, a means of adapting the transmission of operations to latencies that may be observed in the terminal when carrying them out.
  2. Many older and slower terminals do not support either XON/XOFF or DTR handshaking, including hard copy terminals and some very archaic CRTs (including, for example, DEC VT100s). These may require padding characters after certain cursor motions and screen changes.
  3. Entries in terminfo consist of a sequence of fields: o Each field ends with a comma "," (embedded commas may be escaped with a backslash or written as "\054").
  4. The reason for this quirk is to maintain binary compatibility of the compiled terminfo files with other implementations, e.g., the SVr4 systems, which document this. Compiled terminfo files use null-terminated strings, with no lengths. Modifying this would require a new binary format, which would not work with other implementations.
  5. A delay in milliseconds may appear anywhere in a string capability, enclosed in $<..> brackets, as in el=\EK$<5>, and padding characters are supplied by tputs(3x) to provide this delay.
  6. Terminfo is a database describing terminals and a library API for accessing that database.
- **考据注**：本件为 ncurses 项目的 terminfo(5) 手册页（invisible-island.net，页面署 ncurses 6.6 patch 20261219）。查重：库内无 invisible-island.net 的 terminfo(5) 条目；既有 ref10857／10858 为 ncurses 公告页与 FAQ，ref5817 为无 URL 的 ncurses 项目文档，均不同源，故新建。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-01（V60 补证批 b216；official_doc／L3）
