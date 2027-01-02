# RFC 6409: Message Submission for Mail 引用卡

- **性质**：Gellens, R.; Klensin, J. 页面（`https://www.rfc-editor.org/rfc/rfc6409.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b239；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc6409.txt>
- **quote（逐字，1 处）**：
  1. This memo splits message submission from message relay, allowing each
   service to operate according to its own rules (for security, policy,
   etc.), and specifies what actions are to be taken by a submission
   server.

   Message relay is unaffected, and continues to use SMTP over port 25.
- **考据注**：RFC 6409（2011-11，标准轨）文本。查重：references_fulltext 库 source_url 含 rfc6409 0 条（rfc5321 有 1 条 13484，本批复用），V60 树内 grep 该 URL 0 命中（新源；apply 时按 sha256／source_url 二次查重）。记消息提交与中继分家、中继不受影响仍用 25 端口 SMTP。
- **考据日期**：2027-01-02（V60 补证批 b239；official_doc／L3）
