# tmux Wiki：Getting Started 引用卡

- **性质**：The tmux project 页面（`https://github.com/tmux/tmux/wiki/Getting-Started`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b228；source_url 四键查重见考据注）
- **source_url**：<https://github.com/tmux/tmux/wiki/Getting-Started>
- **quote（逐字，6 处）**：
  1. Multiple windows are grouped together into sessions. If a window is part of a
session, it is said to be linked to that session. Windows may be linked to
multiple sessions at the same time, although mostly they are only in one. Each
window in a session has a number, called the window index - the same window may
be linked at different indexes in different sessions.
  2. In summary:

* Programs run in terminals in panes, which each belong to one window.
* Each window has a name and one active pane.
* Windows are linked to one or more sessions.
* Each session has a list of windows, each with an index.
* One of the windows in a session is the current window.
* Sessions are attached to one or more clients, or are detached (attached to no
  clients).
* Each client is attached to one session.
  3. The main uses of tmux are to:

* Protect running programs on a remote server from connection drops by running
  them inside tmux.

* Allow programs running on a remote server to be accessed from multiple
  different local computers.

* Work with multiple programs and shells together in one terminal, a bit like a
  window manager.
  4. * A user connects to a remote server using *ssh(1)* from an *xterm(1)* on their
  work computer and runs several programs: an editor, a compiler and a few
  shells.

* They work with these programs interactively, perhaps start compiling, then
  close the *xterm(1)* with tmux and go home for the day.

* They are then able to connect to the same remote server from home, attach to
  tmux, and continue from where they were previously.
  5. tmux keeps all its state in a single main process, called the tmux server. This
runs in the background and manages all the programs running inside tmux and
keeps track of their output. The tmux server is started automatically when the
user runs a tmux command and by default exits when there are no running
programs.
  6. Users attach to the tmux server by starting a client. This takes over the
terminal where it is run and talks to the server using a socket file in `/tmp`.
Each client runs in one terminal, which may be an *X(7)* terminal such as
*xterm(1)*, the system console, or a terminal inside another program (such as
tmux itself). Each client is identified by the name of the outside terminal
where it is started, for example `/dev/ttypf`.
- **考据注**：本件为 tmux 官方 wiki 的 Getting Started 页（GitHub wiki，经 raw.githubusercontent.com/wiki/tmux/tmux/Getting-Started.md 取原文）。查重：库内无 tmux wiki 条目，故新建。页面记 server 与 client 及 /tmp 套接字、Sessions, windows and panes 三级与术语小结、主要用途与远程接入示例。引文取 wiki 原文 markdown，逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b228；official_doc／L3）
