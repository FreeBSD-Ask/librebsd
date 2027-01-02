# csh(1) — 2.8 BSD Manual Pages 引用卡

- **性质**：Joy W 页面（`https://man.freebsd.org/cgi/man.cgi?manpath=2.8+BSD&query=csh&sektion=1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b218；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?manpath=2.8+BSD&query=csh&sektion=1>
- **quote（逐字，6 处）**：
  1. The shell maintains a list of aliases which can be established, displayed
and modified by the alias and unalias commands. After a command line is
scanned, it is parsed into distinct commands and the first word of each
command, left-to-right, is checked to see if it has an alias. If it does,
then the text which is the alias for that command is reread with the
history mechanism available as though that command were the previous input
line. The resulting words replace the command and argument list. If no
  2. If an alias is found, the word transformation of the input text is
performed and the aliasing process begins again on the reformed input line.
Looping is prevented if the first word of the new text is the same as the
old by flagging it to prevent further aliasing. Other loops are detected
and cause an error.
  3. After the input line is aliased and parsed, and before each command is
executed, variable substitution is performed keyed by `$' characters.
  4. Note that this is a special, late occurring, case of alias substitution,
and only allows words to be prepended to the argument list without
modification.
  5. allowed in an argument list. Command substitutions may substitute no more
characters than are allowed in an argument list. To detect looping, the
shell restricts the number of alias substititutions on a single line to 20.
  6. We now describe the various transformations the shell performs on the input
in the order in which they occur.
- **考据注**：FreeBSD man.cgi 所载 2.8BSD csh(1) 手册页正文抓取件；记替换次序（History→Alias→Variable）、别名替换重读与循环检测、单行 20 次上限。库内无同 URL 旧 ref（同系 4.4BSD csh 另有 ref10822）。
- **考据日期**：2027-01-01（V60 补证批 b218；official_doc／L3）
