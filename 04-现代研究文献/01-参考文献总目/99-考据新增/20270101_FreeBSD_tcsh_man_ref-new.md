# tcsh(1) — FreeBSD 14.1-RELEASE Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=tcsh&sektion=1&manpath=FreeBSD+14.1-RELEASE`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b219；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=tcsh&sektion=1&manpath=FreeBSD+14.1-RELEASE>
- **quote（逐字，6 处）**：
  1. The history builtin command can print, store in a file, restore and clear the history list at any time, and the savehist and histfile shell variables can be set to store the history list automatically on logout and restore it on login.
  2. With -S, the second form saves the history list to filename. If the first word of the savehist shell variable is set to a number, at most that many lines are saved.
  3. Note that login shells do the equivalent of `history -L' on startup and, if savehist is set, `history -S' before exiting.
  4. The default location in which `history -S' and `history -L' look for a history file. If unset, ~/.history is used.
  5. The job control mechanism requires that the stty(1) option `new' be set on some systems. It is an artifact from a `new' implementation of the tty driver which allows generation of interrupt characters from the keyboard to tell jobs to stop.
  6. Shell builtin functions are not stoppable/restartable. Command sequences of the form `a ; b ; c' are also not handled gracefully when stopping is attempted. If you suspend `b', the shell will then immediately execute `c'.
- **考据注**：FreeBSD 手册页服务器 tcsh(1) 渲染页（2027-01-01 curl 直取，HTML pre 段抽取；FreeBSD 的 csh(1) 实为 tcsh）。库内 source_url 四键查重未见同 URL。记 History substitution 一节与 history 内建命令（-S/-L/-M、savehist、histfile、~/.history）、Jobs 一节（stty new 选项）与 BUGS 一节（内建函数不可停／续）。
- **考据日期**：2027-01-01（V60 补证批 b219；official_doc／L3）
