# eventlib(3) — FreeBSD 4.11-RELEASE Manual Pages 引用卡

- **性质**：The FreeBSD Project（ISC eventlib 手册页） 页面（`https://man.freebsd.org/cgi/man.cgi?query=eventlib&sektion=3&manpath=FreeBSD+4.11-RELEASE`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=eventlib&sektion=3&manpath=FreeBSD+4.11-RELEASE>
- **quote（逐字，2 处）**：
  1. This library provides multiple outstanding asynchronous timers and I/O to a
 cooperating application. The model is similar to that of the X Toolkit, in
 that events are registered with the library and the application spends most
 of its time in the evMainLoop () function.
  2. makes the library "thread safe", and permits other library functions to use
 events without disrupting the application's use of events.
- **考据注**：本件是 FreeBSD 4.11-RELEASE 发行版手册页 eventlib(3)（HTML 经页面抽取为文本）；eventlib 为 ISC 的事件处理库，随 BIND 8 时代发行。查重：库内 source_url 无此 URL（新源）。手册页记该库向协作式应用提供多路未完成的异步定时器与 I/O，模型类于 X Toolkit，应用大部分时间在 evMainLoop 函数中。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
