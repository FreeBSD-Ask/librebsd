# termcap(5) — 4.3BSD 手册页（TUHS 收录，1985-11-01） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man5/termcap.5`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b224；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/man/man5/termcap.5>
- **quote（逐字，7 处）**：
  1. The first name is always two characters long and is used by older systems which store the terminal type in a 16-bit word in a system-wide data base. The second name given is the most common abbreviation for the terminal, the last name given should be a long name fully identifying the terminal, and all others are understood as synonyms for the terminal name.
  2. All names but the first and last should be in lower case and contain no blanks; the last name may well contain upper case and blanks for readability.
  3. -w	Wide mode (more than 80 columns)	vt100-w
-am	With automatic margins (usually default)	vt100-am
-nam	Without automatic margins	vt100-nam
-n	Number of lines on the screen	aaa-60
-na	No arrow keys (leave them in local)	concept100-na
-np	Number of pages of memory	concept100-4p
-rv	Reverse video	concept100-rv
  4. To easily test a new terminal description you can set the environment variable TERMCAP to the absolute pathname of a file containing the description you are working on and programs will look there rather than in /etc/termcap.
  5. TERMCAP can also be set to the termcap entry itself to avoid reading the file when starting up a program.
  6. The number of columns on each line of the display is given by the co numeric capability. If the display is a CRT, then the number of lines on the screen is given by the li capability.
  7. -n	Number of lines on the screen	aaa-60
-na	No arrow keys (leave them in local)	concept100-na
-np	Number of pages of memory	concept100-4p
- **考据注**：TUHS 源码树 4.3BSD/usr/man/man5/termcap.5 的 roff 源文（TH 行 TERMCAP 5 1 November 1985；2027-01-01 curl 直取，pre 段抽取）。查重：库内 4.3BSD 手册页路径零行（既有 ref10769 为 4.4BSD termcap(3)，不同页），故新建。引文按 roff 句读渲染（去掉 .B/.I 等宏与换行），字词未改。记条目首名两字符供 16 位字旧系统、末名长名、大小写规则、七种后缀表、TERMCAP 环境变量两用、Basic Capabilities 的 co 与 li。
- **考据日期**：2027-01-01（V60 补证批 b224；official_doc／L3）
