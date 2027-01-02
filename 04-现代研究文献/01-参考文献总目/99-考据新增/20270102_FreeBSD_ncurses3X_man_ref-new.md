# ncurses(3X) — FreeBSD 手册页（字符格终端接口库） 引用卡

- **性质**：Zeyd M. Ben-Halim; Eric S. Raymond; Thomas E. Dickey 页面（`https://man.freebsd.org/cgi/man.cgi?query=curses&sektion=3`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b227；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=curses&sektion=3>
- **quote（逐字，8 处）**：
  1. Frequent changes to the terminal screen can cause unpleasant flicker or
inefficient use of the communication channel to the device, so as a rule
the library does not update it automatically.  Therefore, after using
curses functions to accumulate a set of desired updates that make sense to
present together, call refresh(3X) to tell the library to make the user's
screen look like stdscr.  The library optimizes its output by computing a
minimal volume of operations to mutate the screen from its state at the
previous refresh to the new one.  Effective optimization demands accurate
information about the terminal device: the management of such information
is the province of the terminfo(3X) API, a feature of every standard curses
implementation.
  2. A curses library does not manage overlapping windows (but see below).  You
can either use stdscr to manage one screen-filling window, or tile the
screen into non-overlapping windows and not use stdscr at all.  Mixing the
two approaches will result in unpredictable and undesired effects.
  3. Unless a hardware terminal is interfaced into a
terminal concentrator (which does flow control), an application must manage
flow itself to prevent overruns and data loss.
  4. It is important that your application use the correct screen size.
Automatic detection thereof is not always possible because an application
may be running on a host that does not honor NAWS (Negotiations About
Window Size) or as a different user ID than the owner of the terminal
device file.  Setting COLUMNS and/or LINES overrides the library's use of
the screen size obtained from the operating system.
  5. The COLUMNS and LINES variables may be specified independently.  This
property is useful to circumvent misfeatures of legacy terminal type
descriptions; xterm(1) descriptions specifying 65 lines were once
notorious.  For best results, avoid specifying cols and lines capability
codes in terminfo descriptions of terminal emulators.
  6. Most terminal type descriptions in the terminfo database detail hardware
devices.  Many people use curses-based applications in terminal emulator
programs that run in a windowing environment.  These programs can duplicate
all of the important features of a hardware terminal, but often lack their
limitations.  Chief among these absent drawbacks is the problem of data
flow management; that is, limiting the speed of communication to what the
hardware could handle.
  7. "HISTORY" examines points of detail in ncurses and other curses
implementations over the decades of their development, particularly
where precedent or inertia have frustrated better design (and, in a few
cases, where such inertia has been overcome).
  8. ncurses permits control of the terminal screen's contents; abstraction and
subdivision thereof with windows and pads; acquisition of keyboard and
mouse events; selection of color and rendering attributes (such as bold or
underline); the definition and use of soft label keys; access to the term-
info terminal capability database; a termcap compatibility interface; and
an abstraction of the system's API for manipulating the terminal (such as
termios(3)).
- **考据注**：本件为 FreeBSD man.cgi 所载 ncurses(3X) 手册页（FreeBSD 15.2-RELEASE and Ports.quarterly，页面署 ncurses 6.6 patch 20251230）。查重：库内 man.cgi?query=curses 0 行；既有 ref10957 为 NetBSD curses(3)、ref10821 为 4.4BSD curses(3)、ref2696 为 4.4BSD 论文，均不同源，故新建。HTML 抽取后逐行去行首缩进、保留段内双空格与制表符，引文逐字未改。
- **考据日期**：2027-01-02（V60 补证批 b227；official_doc／L3）
