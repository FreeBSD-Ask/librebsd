# Postfix manual - aliases(5) 引用卡

- **性质**：Wietse Venema / The Postfix Project 页面（`https://www.postfix.org/aliases.5.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://www.postfix.org/aliases.5.html>
- **quote（逐字，2 处）**：
  1. Normally, the aliases(5) table is specified as a text file that serves
as input to the postalias(1) command to create an indexed file for fast
lookup. The location of this file is system-dependent. This text will
use /path/to/aliases.
  2. Users can control delivery of their own mail by setting up .forward
files in their home directory. Lines in per-user .forward files have
the same syntax as the right-hand side of aliases(5) entries.
- **考据注**：本件是 Postfix 手册页 aliases(5)（HTML）。查重：库内无此 URL，故新建。HTML 经 b211 抽取器转文本（连字符断行按原样保留），引文按抽取文本逐字。页面记：别名表为可选表，由 local(8) 投递代理处理；通常为文本文件，经 postalias(1) 生成索引文件；文本改动后执行 newaliases 重建；.forward 语法与 aliases 条目右侧相同。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
