# tmux Wiki：FAQ 引用卡

- **性质**：The tmux project 页面（`https://github.com/tmux/tmux/wiki/FAQ`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b228；source_url 四键查重见考据注）
- **source_url**：<https://github.com/tmux/tmux/wiki/FAQ>
- **quote（逐字，3 处）**：
  1. Check if tmux is still running with `pgrep` or `ps`. If not, then the server
probably crashed or was killed and the sessions are gone.

If tmux is still running, most likely something deleted the socket in `/tmp`.
The tmux server can be asked to recreate its socket by sending it the `USR1`
signal, for example: `pkill -USR1 tmux`
  2. The environment variable `TERM` tells applications the name of a terminal
description to read from the *terminfo(5)* database. Each description consists
of a number of named capabilities which tell applications what to send to
control the terminal. For example, the `cup` capability contains the escape
sequence used to move the cursor up.
  3. It is already widely available. `tmux` and `tmux-256color` entries are provided
by modern *ncurses(3)* and can be used instead by setting the `default-terminal`
option.
- **考据注**：本件为 tmux 官方 wiki 的 FAQ 页（GitHub wiki，经 raw.githubusercontent.com/wiki/tmux/tmux/FAQ.md 取原文）。查重：库内无 tmux FAQ 条目，故新建。页面记 TERM 与 terminfo(5) 的关系、tmux 内用 screen 描述之由、no sessions 与套接字之失、发布节奏。引文取 wiki 原文 markdown，逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b228；official_doc／L3）
