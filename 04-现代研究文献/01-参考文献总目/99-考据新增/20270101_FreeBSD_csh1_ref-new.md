# csh(1) — FreeBSD Manual Pages（tcsh 6.22.04） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=csh&sektion=1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b218；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=csh&sektion=1>
- **quote（逐字，3 处）**：
  1. (Alias substitution is no exception: quoting in any way any character
of a word for which an alias has been defined prevents substitution of the
alias. The usual way of quoting an alias is to precede it with a
backslash.)
  2. The shell maintains a list of aliases which can be set, unset and printed
by the alias and unalias commands. After a command line is parsed into
simple commands (see Commands) the first word of each command, left-to-
right, is checked to see if it has an alias. If so, the first word is
replaced by the alias. If the alias contains a history reference, it
undergoes History substitution (q.v.) as though the original command were
the previous input line. If the alias does not contain a history
reference, the argument list is left untouched.
  3. To detect looping, the shell restricts the number of alias substitutions on
a single line to 20.
- **考据注**：FreeBSD csh(1) 手册页（tcsh 6.22.04）正文抓取件；记别名替换次序与引号阻止替换、单行 20 次上限。库内无同 URL 旧 ref。
- **考据日期**：2027-01-01（V60 补证批 b218；official_doc／L3）
