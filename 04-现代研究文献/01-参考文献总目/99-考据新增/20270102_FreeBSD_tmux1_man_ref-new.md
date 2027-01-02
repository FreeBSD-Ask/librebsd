# tmux(1) — FreeBSD 手册页（终端复用器） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=tmux&sektion=1`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b228；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=tmux&sektion=1>
- **quote（逐字，7 处）**：
  1. A session is a single collection of pseudo terminals under the management
of tmux.  Each session has one or more windows linked to it.  A window
occupies the entire screen and may be split into rectangular panes, each of
which is a separate pseudo terminal (the pty(4) manual page documents the
technical details of pseudo terminals).  Any number of tmux instances may
connect to the same session, and any number of windows may be present in
the same session.	Once all sessions are killed, tmux exits.
  2. In tmux, a session is displayed on screen by a client and all sessions are
managed by a single server.  The server and each client are separate
processes which communicate through a socket in /tmp.
  3. The tmux server manages clients, sessions, windows and panes.  Clients are
attached to sessions to interact with them, either when they are created
with the new-session command, or later with the attach-session command.
Each session has one or more windows linked into it.  Windows may be linked
to multiple sessions and are made up of one or more panes, each of which
contains a pseudo terminal.  Commands for creating, linking and otherwise
manipulating windows are covered in the "WINDOWS AND PANES" section.
  4. Each session is persistent and will survive accidental disconnection (such
as ssh(1) connection timeout) or intentional detaching (with the `C-b d'
key strokes).  tmux may be reattached using:

	   $ tmux attach
  5. The TERM environment variable must be set to "screen" for all
programs running inside tmux.  New windows will automatically have
"TERM=screen" added to their environment, but care must be taken
not to reset this in shell start-up files.
  6. default-terminal terminal
             Set the default terminal for new windows created in this
             session - the default value of the TERM environment
             variable.	For tmux to work correctly, this must be set to
             `screen', `tmux' or a derivative of them.
  7. terminal-overrides string
             Contains a list of entries which override terminal
             descriptions read using terminfo(5).  string is a comma-
             separated list of items each a colon-separated string made
             up of a terminal type pattern (matched using fnmatch(3))
             and a set of name=value entries.
- **考据注**：本件为 FreeBSD 15.2 手册页 tmux(1) 的 ASCII 页面文本（man.freebsd.org，manpath=FreeBSD+15.2-RELEASE+and+Ports）。查重：库内 tmux 记载仅见于 NetBSD 8.0 发行说明等旁证，无 tmux(1) 手册页条目；2027-01-02 在 01-参考文献总目 与 99-考据新增 检索无同源卡片，故新建（references_fulltext.duckdb 当刻为其他进程占用，四键查重待应用器复核）。页面记会话／窗口／窗格三级与伪终端、客户端与服务器套接字、持久与重接、TERM 约定与 terminfo(5) 覆盖。引文取页面 ASCII 抽取文本，逐行去掉行首缩进，行内空白（含制表符）原样保留。
- **考据日期**：2027-01-02（V60 补证批 b228；official_doc／L3）
