# csh(1) — NetBSD Manual Pages（NetBSD General Commands Manual） 引用卡

- **性质**：The NetBSD Project 页面（`https://man.netbsd.org/csh.1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b219；source_url 四键查重见考据注）
- **source_url**：<https://man.netbsd.org/csh.1>
- **quote（逐字，2 处）**：
  1. A job being run in the background will stop if it tries to read from the terminal. Background jobs are normally allowed to produce output, but this can be disabled by giving the command ``stty tostop''.
  2. If you are running a job and wish to do something else you may hit the key ^Z (control-Z) which sends a STOP signal to the current job. The shell will then normally show that the job has been `Stopped', and print another prompt. You can then manipulate the state of this job, putting it in the background with the bg command, or run some other commands and eventually bring the job back into the foreground with the foreground command fg.
- **考据注**：man.netbsd.org 的 NetBSD csh(1) 渲染页（2027-01-01 curl 直取，HTML pre 段抽取）；库内 source_url 四键查重未见同 URL（原 10822 为 TUHS 4.4BSD csh.1、无 fulltext）。记 History substitutions 与 Jobs 两节：历史替换的用法与 ^ 缩写、后台作业读终端即停与 stty tostop、^Z 发 STOP 信号与 fg/bg 恢复。
- **考据日期**：2027-01-01（V60 补证批 b219；official_doc／L3）
