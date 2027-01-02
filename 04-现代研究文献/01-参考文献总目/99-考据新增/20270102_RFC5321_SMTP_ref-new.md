# RFC 5321: Simple Mail Transfer Protocol 引用卡

- **性质**：J. Klensin 页面（`https://www.rfc-editor.org/rfc/rfc5321.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b238；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc5321.txt>
- **quote（逐字，5 处）**：
  1. A "relay" SMTP
   system (usually referred to just as a "relay") receives mail from an
   SMTP client and transmits it, without modification to the message
   data other than adding trace information, to another SMTP server for
   further relaying or for delivery.
  2. In other words, message transfer can occur in a single connection
   between the original SMTP-sender and the final SMTP-recipient, or can
   occur in a series of hops through intermediary systems.  In either
   case, once the server has issued a success response at the end of the
   mail data, a formal handoff of responsibility for the message occurs:
   the protocol requires that a server MUST accept responsibility for
   either delivering the message or properly reporting the failure to do
   so (see Sections 6.1, 6.2, and 7.8, below).
  3. When the receiver-SMTP accepts a piece of mail (by sending a "250 OK"
   message in response to DATA), it is accepting responsibility for
   delivering or relaying the message.  It must take this responsibility
   seriously.  It MUST NOT lose the message for frivolous reasons, such
   as because the host later crashes or because of a predictable
   resource shortage.
  4. There is no inherent relationship between either "reverse" (from
   MAIL, SAML, etc., commands) or "forward" (RCPT) addresses in the SMTP
   transaction ("envelope") and the addresses in the header section.
   Receiving systems SHOULD NOT attempt to deduce such relationships and
   use them to alter the header section of the message for delivery.
   The popular "Apparently-to" header field is a violation of this
   principle as well as a common source of unintended information
   disclosure and SHOULD NOT be used.
  5. For example, mail received at relay host xyz.com with envelope
   commands

      MAIL FROM:<userx@y.foo.org>
      RCPT TO:<@hosta.int,@jkl.org:userc@d.bar.org>

   will normally be sent directly on to host d.bar.org with envelope
   commands

      MAIL FROM:<userx@y.foo.org>
      RCPT TO:<userc@d.bar.org>
- **考据注**：本件是 RFC 5321（2008 年 10 月）的纯文本抽取件（rfc-editor.org）。查重：references_fulltext 库 source_url 含 rfc5321 者 0 条（新源；apply 时按 sha256／source_url 二次查重）。文件记 relay 的定义、成功应答后的责任交接、250 OK 即承担投递或中继之责、信封地址与信头地址无固有关系，及 RCPT 的源路由示例。
- **考据日期**：2027-01-02（V60 补证批 b238；official_doc／L3）
