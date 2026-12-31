# make(1)（NetBSD Manual Pages） 引用卡

- **性质**：The NetBSD Project 页面（`https://man.netbsd.org/make.1`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b205；source_url 四键查重见考据注）
- **source_url**：<https://man.netbsd.org/make.1>
- **quote（逐字，4 处）**：
  1. make [ -BeikNnqrSstWwX ] [ -C directory ] [ -D variable ] [ -d flags ] [ -f makefile ] [ -I directory ] [ -J private ] [ -j max_jobs ] [ -m directory ] [ -T file ] [ -V variable ] [ -v variable ] [ variable = value ...] [ target ...]
  2. .if [ ! ] expression [ operator expression ...] Test the value of an expression.
  3. -j max_jobs Specify the maximum number of jobs that make may have running at any one time.
  4. The value of max_jobs is saved in .MAKE.JOBS .
- **考据注**：本件是 NetBSD make(1) 手册页（man.netbsd.org/make.1，NetBSD-current）正文抓取件；SYNOPSIS 列 -j max_jobs，条件语法段列 .if。
- **考据日期**：2027-01-01（V60 补证批 b205；official_doc／L3）
