# nex/nvi FAQ（OpenBSD usr.bin/vi） 引用卡

- **性质**：Keith Bostic（Berkeley） 页面（`https://raw.githubusercontent.com/openbsd/src/master/usr.bin/vi/FAQ`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b217；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/openbsd/src/master/usr.bin/vi/FAQ>
- **quote（逐字，2 处）**：
  1. This is almost certainly a problem with the system's terminfo or termcap information for your terminal. If the terminfo/termcap entry doesn't have the settable scrolling region capabilities, or the more powerful scrolling commands, these behaviors can result. Historic implementations of vi, and some of the vi clones, don't suffer from this problem because they wrote their own screen support instead of using the curses library.
  2. Historic vi's were inconsistent as to the final position of the cursor, and, to make matter worse, the final cursor position also depended on whether the put text came from a named or unnamed buffer! Vi follows the POSIX 1003.2 standard on this one, and makes this consistent, always placing the cursor on the first character.
- **考据注**：查重：无同 URL 件；为 OpenBSD 源码树 usr.bin/vi/FAQ，逐字引文取自纯文本原文。
- **考据日期**：2027-01-01（V60 补证批 b217；official_doc／L3）
