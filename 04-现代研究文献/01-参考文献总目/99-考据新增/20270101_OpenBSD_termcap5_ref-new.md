# termcap(5) — terminal capability database（OpenBSD manual page） 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/termcap.5`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b217；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/termcap.5>
- **quote（逐字，3 处）**：
  1. The termcap file is a database describing terminals, used, for example, by vi(1) and curses(3).
  2. The most effective way to prepare a terminal description is by imitating the description of a similar terminal in termcap and to build up a description gradually, using partial descriptions with vi(1) to check that they are correct. Be aware that a very unusual terminal may expose deficiencies in the ability of the termcap file to describe it or bugs in vi(1).
  3. To get the padding for insert-line right (if the terminal manufacturer did not document it), a severe test is to use vi(1) to edit /etc/passwd at 9600 baud, delete roughly 16 lines from the middle of the screen, then hit the `u' key several times quickly. If the display messes up, more padding is usually needed.
- **考据注**：查重：references_fulltext 仅有 4.4BSD termcap.3（ref10769），无 man.openbsd.org/termcap.5 同 URL 件；逐字引文取自页面正文抽取文本（空白归一）。
- **考据日期**：2027-01-01（V60 补证批 b217；official_doc／L3）
