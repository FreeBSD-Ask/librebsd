# RFC 821: Simple Mail Transfer Protocol 引用卡

- **性质**：Postel, J. 页面（`https://www.rfc-editor.org/rfc/rfc821.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b235；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc821.txt>
- **quote（逐字，1 处）**：
  1.       The forward-path may be a source route of the form
      "@ONE,@TWO:JOE@THREE", where ONE, TWO, and THREE are hosts.  This
      form is used to emphasize the distinction between an address and a
      route.  The mailbox is an absolute address, and the route is
      information about how to get there.  The two concepts should not
      be confused.
- **考据注**：本件是 RFC 821 纯文本（rfc-editor 官方文本，1982 年 8 月）；卡目录与 references_fulltext 的 reference 表按 source_url LIKE '%rfc-editor%821%' 与 '%rfc821%' 查 0 命中（新源）。文本记 SMTP 的 MAIL／RCPT／DATA 流程、第 3.6 节 RELAYING 的源路由机制与第 3.7 节 DOMAINS 的域寻址。
- **考据日期**：2027-01-02（V60 补证批 b235；official_doc／L3）
