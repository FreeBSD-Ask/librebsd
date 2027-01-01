# tcsh(1) — FreeBSD Manual Pages 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=tcsh&sektion=1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b220；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=tcsh&sektion=1>
- **quote（逐字，15 处）**：
  1. A job being run in the background stops if it tries to read from the
terminal.	Background jobs are normally allowed to produce output, but this
can be disabled by giving the command `stty tostop'.  If you set this tty
option, then background jobs will stop when they try to produce output like
they do when they try to read input.
  2. If you are running a job and wish to do something else you may hit the
suspend key (usually `^Z'), which sends a STOP signal to the current job.
The shell will then normally indicate that the job has been `Suspended' and
print another prompt.  If the listjobs shell variable is set, all jobs will
  3. it as `%1'.  Just naming a job brings it to the foreground; thus `%1' is a
synonym for `fg %1', bringing job 1 back into the foreground.  Similarly,
saying `%1 &' resumes job 1 in the background, just like `bg %1'.	A job
can also be named by an unambiguous prefix of the string typed in to start
it: `%ex' would normally restart a suspended ex(1) job, if there were only
one suspended job whose name began with the string `ex'.  It is also
  4. The shell maintains a notion of the current and previous jobs.  In output
pertaining to jobs, the current job is marked with a `+' and the previous
job with a `-'.  The abbreviations `%+', `%', and (by analogy with the
syntax of the history mechanism) `%%' all refer to the current job, and
`%-' refers to the previous job.
  5. process files containing command scripts are described later.)  The shell
repeatedly reads a line of command input, breaks it into words, places it
on the command history list, parses it and executes each command in the
line.
  6. by the alias and unalias commands.  After a command line is parsed into
simple commands (see Commands) the first word of each command, left-to-
right, is checked to see if it has an alias.  If so, the first word is
replaced by the alias.  If the alias contains a history reference, it
  7. Each command, or ``event'', input from the terminal is saved in the history
list.  The previous command is always saved, and the history shell variable
  8. The shell associates a job with each pipeline.  It keeps a table of current
jobs, printed by the jobs command, and assigns them small integer numbers.
  9. The job control mechanism requires that the stty(1) option `new' be set on
some systems.  It is an artifact from a `new' implementation of the tty
driver which allows generation of interrupt characters from the keyboard to
tell jobs to stop.  See stty(1) and the setty builtin command for details
on setting options in the new tty driver.
  10. The shell learns immediately whenever a process changes state.  It normally
informs you whenever a job becomes blocked so that no further progress is
possible, but only right before it prints a prompt.  This is done so that
  11. Throughout this manual, features of tcsh
not found in most csh(1) implementations (specifically, the 4.4BSD csh) are
labeled with `(+)', and features which are present in csh(1) but not
usually documented are labeled with `(u)'.
  12. This manual describes tcsh as a single entity, but experienced csh(1) users
will want to pay special attention to tcsh's new features.
  13. An enhanced history mechanism.  Events in the history list are time-
stamped.  See also the history command and its associated shell variables,
  14. the previously undocumented `#' event specifier and new modifiers under
History substitution, the *-history, history-search-*, i-search-*, vi-
  15. #	 The current event.  This should be used carefully in csh(1),
where there is no check for recursion.  tcsh allows 10 levels
of recursion.	(+)
- **考据注**：本件是 FreeBSD 手册页服务 tcsh(1) 的页面文本抽取件（FreeBSD 15.2-RELEASE and Ports.quarterly）；库内 %tcsh% 查重 0 行（新源）。页面记 tcsh 与 csh(1) 的关系、作业控制、历史替换、别名替换与 (+)／(u) 标注体例。
- **考据日期**：2027-01-01（V60 补证批 b220；official_doc／L3）
